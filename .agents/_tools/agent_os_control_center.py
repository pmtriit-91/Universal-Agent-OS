#!/usr/bin/env python3
"""Localhost-only Control Center for Universal Agent OS."""

from __future__ import annotations

import argparse
import json
import secrets
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, unquote, urlparse

from agent_os_capability_lifecycle import CapabilityLifecycleService
from agent_os_context_memory import ContextMemoryService, load_json
from agent_os_domain import candidate_show, lifecycle_snapshot, memory_snapshot, overview, research_snapshot, settings_snapshot, skill_show, skills_list, simulate, usage_review
from agent_os_transactions import TransactionService

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "control-center"
MAX_BODY = 1024 * 1024
REVIEWED_BODY = 64 * 1024
MAX_RESPONSE = 64 * 1024
CSP = "default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'"


class ControlCenterServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, address: tuple[str, int], token: str, session_seconds: int, transactions: TransactionService | None = None, capability_transactions: CapabilityLifecycleService | None = None, memory_transactions: ContextMemoryService | None = None):
        if address[0] != "127.0.0.1":
            raise ValueError("Control Center must bind exactly 127.0.0.1")
        transactions = transactions or TransactionService()
        capability_transactions = capability_transactions or CapabilityLifecycleService(transactions.root)
        memory_transactions = memory_transactions or ContextMemoryService(transactions.root)
        roots = {transactions.root.resolve(), capability_transactions.root.resolve(), memory_transactions.root.resolve()}
        if len(roots) != 1:
            raise ValueError("Control Center services must bind one project root")
        super().__init__(address, ControlCenterHandler)
        self.session_token = token
        self.session_deadline = time.monotonic() + session_seconds
        self.transactions = transactions
        self.capability_transactions = capability_transactions
        self.memory_transactions = memory_transactions
        self.project_id = transactions.project_id()
        if not self.project_id or capability_transactions.document("project/project-binding.json", {}).get("project_id") != self.project_id or memory_transactions.binding().get("project_id") != self.project_id:
            self.server_close()
            raise ValueError("Control Center project identity unavailable or inconsistent")

    @property
    def origin(self) -> str:
        return f"http://127.0.0.1:{self.server_address[1]}"


class ControlCenterHandler(BaseHTTPRequestHandler):
    server: ControlCenterServer

    def log_message(self, _format: str, *_args: Any) -> None:
        return

    def security_headers(self) -> None:
        self.send_header("Content-Security-Policy", CSP)
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Frame-Options", "DENY")

    def send_payload(self, status: int, payload: bytes, content_type: str) -> None:
        self.send_response(status)
        self.security_headers()
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def send_json(self, status: int, data: Any) -> None:
        payload = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        if len(payload) > MAX_RESPONSE:
            status = HTTPStatus.REQUEST_ENTITY_TOO_LARGE
            payload = (json.dumps({"ok": False, "reason_codes": ["RESPONSE_BOUND_EXCEEDED"],
                                   "next_safe_action": "NARROW_THE_REQUEST", "mutation_authority": False},
                                  indent=2) + "\n").encode("utf-8")
        self.send_payload(status, payload, "application/json; charset=utf-8")

    def request_host_valid(self) -> bool:
        return self.headers.get("Host", "") == f"127.0.0.1:{self.server.server_address[1]}"

    def authenticated(self) -> tuple[bool, str]:
        if time.monotonic() > self.server.session_deadline:
            return False, "SESSION_EXPIRED"
        value = self.headers.get("Authorization", "")
        supplied = value.removeprefix("Bearer ") if value.startswith("Bearer ") else ""
        if not supplied or not secrets.compare_digest(supplied, self.server.session_token):
            return False, "AUTH_REQUIRED"
        return True, ""

    def api_guard(self, mutation: bool = False) -> bool:
        if not self.request_host_valid():
            self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": {"code": "HOST_REJECTED", "message": "Invalid Host header."}})
            return False
        authenticated, reason = self.authenticated()
        if not authenticated:
            status = HTTPStatus.UNAUTHORIZED if reason == "AUTH_REQUIRED" else HTTPStatus.FORBIDDEN
            self.send_json(status, {"ok": False, "error": {"code": reason, "message": reason.replace("_", " ").title()}})
            return False
        if mutation and self.headers.get("Origin") != self.server.origin:
            self.send_json(HTTPStatus.FORBIDDEN, {"ok": False, "error": {"code": "ORIGIN_REJECTED", "message": "Mutation requires exact same origin."}})
            return False
        return True

    def read_json(self, maximum: int = MAX_BODY) -> Any:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            raise ValueError("Invalid Content-Length")
        if length <= 0 or length > maximum:
            raise ValueError("Request body size is invalid")
        return json.loads(self.rfile.read(length))

    def serve_static(self, relative: str, content_type: str) -> None:
        path = STATIC / relative
        try:
            payload = path.read_bytes()
        except OSError:
            self.send_json(HTTPStatus.NOT_FOUND, {"ok": False, "error": {"code": "NOT_FOUND", "message": relative}})
            return
        self.send_payload(HTTPStatus.OK, payload, content_type)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if not self.request_host_valid():
            self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": {"code": "HOST_REJECTED", "message": "Invalid Host header."}})
            return
        if parsed.path == "/":
            self.serve_static("index.html", "text/html; charset=utf-8")
            return
        if parsed.path == "/app.js":
            self.serve_static("app.js", "text/javascript; charset=utf-8")
            return
        if parsed.path == "/styles.css":
            self.serve_static("styles.css", "text/css; charset=utf-8")
            return
        if parsed.path == "/mission.js":
            self.serve_static("mission.js", "text/javascript; charset=utf-8")
            return
        if not parsed.path.startswith("/api/"):
            self.send_json(HTTPStatus.NOT_FOUND, {"ok": False, "error": {"code": "NOT_FOUND", "message": parsed.path}})
            return
        if not self.api_guard():
            return
        try:
            from control_center.owner_surface import explain, orient, settings, support_matrix, unsupported
            if parsed.path in {"/api/owner/orient", "/api/memory"}:
                result = orient(self.server.memory_transactions)
            elif parsed.path == "/api/owner/project":
                from control_center.mission_control import project_view
                selected = parse_qs(parsed.query).get("stage", [None])[0]
                result = project_view(self.server.memory_transactions, selected)
            elif parsed.path in {"/api/owner/settings", "/api/settings"}:
                result = settings(self.server.transactions)
            elif parsed.path == "/api/owner/support":
                result = support_matrix()
            elif parsed.path == "/api/owner/explain":
                topic = parse_qs(parsed.query).get("topic", [""])[0]
                result = explain(topic, self.server.memory_transactions, self.server.transactions)
            elif parsed.path == "/api/memory/tasks":
                result = unsupported("BROAD_TASK_HISTORY_UNSUPPORTED", "USE_OWNER_ORIENT")
            elif parsed.path == "/api/memory/handoffs":
                result = unsupported("BROAD_HANDOFF_HISTORY_UNSUPPORTED", "USE_OWNER_ORIENT")
            elif parsed.path == "/api/transactions":
                result = unsupported("RAW_TRANSACTION_QUEUE_UNSUPPORTED", "USE_DOMAIN_REVIEW_ENDPOINT")
            elif (parsed.path in {"/api/overview", "/api/skills", "/api/research", "/api/lifecycle", "/api/routing"}
                  or parsed.path.startswith("/api/skills/") or parsed.path.startswith("/api/research/")):
                result = unsupported("LEGACY_BROAD_READ_UNSUPPORTED", "USE_OWNER_API")
            else:
                self.send_json(HTTPStatus.NOT_FOUND, {"ok": False, "error": {"code": "NOT_FOUND", "message": parsed.path}})
                return
            self.send_json(HTTPStatus.OK if result.get("ok") else HTTPStatus.UNPROCESSABLE_ENTITY, result)
        except (ValueError, json.JSONDecodeError) as exc:
            self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": {"code": "INVALID_INPUT", "message": str(exc)}})
        except Exception:
            self.send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"ok": False, "error": {"code": "INTERNAL_ERROR", "message": "Control Center operation failed."}})

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if not parsed.path.startswith("/api/"):
            self.send_json(HTTPStatus.NOT_FOUND, {"ok": False, "error": {"code": "NOT_FOUND", "message": parsed.path}})
            return
        if not self.api_guard(mutation=True):
            return
        try:
            body = self.read_json(REVIEWED_BODY)
            if not isinstance(body, dict):
                raise ValueError("JSON body must be an object")
            if parsed.path in {"/api/owner/settings/review", "/api/settings/plan"}:
                result = self.server.transactions.plan_reviewed_settings(body.get("changes"))
            elif parsed.path in {"/api/owner/settings/apply", "/api/settings/apply"}:
                from control_center.owner_surface import apply_settings
                result = apply_settings(self.server.transactions, body.get("review"), body.get("confirm"))
            elif parsed.path in {"/api/owner/settings/result", "/api/settings/result"}:
                result = self.server.transactions.reviewed_settings_result(body.get("review"))
            elif parsed.path == "/api/lifecycle/recover":
                result = {"ok": False, "reason_codes": ["CAPABILITY_RECOVERY_REVIEW_UNSUPPORTED"],
                          "supported": False, "mutation_authority": False}
            elif parsed.path in {"/api/owner/recovery/review", "/api/memory/recovery/review"}:
                result = self.server.memory_transactions.review_recovery(str(body.get("plan_id", "")))
            elif parsed.path in {"/api/owner/recovery/apply", "/api/memory/recovery/apply"}:
                from control_center.owner_surface import apply_recovery
                result = apply_recovery(self.server.memory_transactions, body.get("review"), body.get("confirm"))
            elif parsed.path.startswith("/api/transactions/") and parsed.path.endswith("/apply"):
                result = {"ok": False, "reason_codes": ["EXPLICIT_TRANSACTION_DOMAIN_REQUIRED"],
                          "supported": False, "mutation_authority": False}
            elif (parsed.path.startswith("/api/memory/") or parsed.path.startswith("/api/skills/")):
                result = {"ok": False, "reason_codes": ["OWNER_CONTROL_UNSUPPORTED"],
                          "supported": False, "next_safe_action": "USE_REVIEWED_SETTINGS_OR_CONTEXT_RECOVERY",
                          "mutation_authority": False}
            else:
                self.send_json(HTTPStatus.NOT_FOUND, {"ok": False, "error": {"code": "NOT_FOUND", "message": parsed.path}})
                return
            creates_review = parsed.path.endswith("/plan") or parsed.path == "/api/owner/settings/review"
            success_status = HTTPStatus.CREATED if creates_review and result.get("ok") else HTTPStatus.OK
            self.send_json(success_status if result.get("ok") else HTTPStatus.CONFLICT, result)
        except (ValueError, json.JSONDecodeError) as exc:
            self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": {"code": "INVALID_INPUT", "message": str(exc)}})
        except Exception:
            self.send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"ok": False, "error": {"code": "INTERNAL_ERROR", "message": "Control Center mutation failed."}})


def main() -> None:
    parser = argparse.ArgumentParser(description="Serve the local Agent OS Control Center")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--session-seconds", type=int, default=1800)
    args = parser.parse_args()
    if args.host != "127.0.0.1" or not 60 <= args.session_seconds <= 86400 or not 0 <= args.port <= 65535:
        print(json.dumps({"ok": False, "reason_codes": ["UNSAFE_SERVER_CONFIGURATION"]}, indent=2))
        raise SystemExit(2)
    token = secrets.token_urlsafe(32)
    try:
        server = ControlCenterServer((args.host, args.port), token, args.session_seconds)
    except OSError:
        print(json.dumps({"ok": False, "reason_codes": ["LOCAL_PORT_UNAVAILABLE"], "port": args.port,
                          "next_action": "STOP_THE_EXISTING_SERVER_OR_SELECT_AN_EXPLICIT_PORT"}), flush=True)
        raise SystemExit(2) from None
    print(json.dumps({"ok": True, "url": f"{server.origin}/?token={token}", "bind": args.host, "port": server.server_address[1], "session_seconds": args.session_seconds}, ensure_ascii=False), flush=True)
    try:
        server.serve_forever(poll_interval=0.25)
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
