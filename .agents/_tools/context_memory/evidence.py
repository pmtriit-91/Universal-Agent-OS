"""Git evidence and repository-reference helpers for Context Memory."""

from __future__ import annotations

import os
import queue
import signal
import subprocess
import threading
from typing import Any

_UNSET = object()


def _process_options() -> dict[str, Any]:
    if os.name == "nt":
        return {"creationflags": getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)}
    return {"start_new_session": True}


def _terminate_process_tree(process: subprocess.Popen[bytes]) -> None:
    if os.name == "nt":
        try:
            subprocess.run(
                ["taskkill.exe", "/PID", str(process.pid), "/T", "/F"],
                capture_output=True, timeout=5, check=False,
            )
        except (OSError, subprocess.TimeoutExpired):
            pass
    else:
        for command in (signal.SIGTERM, signal.SIGKILL):
            try:
                os.killpg(process.pid, command)
            except OSError:
                pass
            try:
                process.wait(timeout=1)
            except subprocess.TimeoutExpired:
                continue
            break
    if process.poll() is None:
        try:
            process.kill()
            process.wait(timeout=1)
        except (OSError, subprocess.TimeoutExpired):
            pass


class GitEvidenceBatch:
    """One HEAD-bound, fail-closed Git evidence read session."""

    def __init__(self, service: Any, *, timeout_seconds: float = 10, max_blob_bytes: int = 1_048_576):
        self.service = service
        self.timeout_seconds = timeout_seconds
        self.max_blob_bytes = max_blob_bytes
        self._process: subprocess.Popen[bytes] | None = None
        self._closed = False
        self._head: object | str | None = _UNSET
        self._ancestry: dict[tuple[str, str], bool] = {}
        self._lock = threading.Lock()

    def __enter__(self) -> GitEvidenceBatch:  # noqa: PYI034 - Python 3.10 compatible
        return self

    def __exit__(self, *_error: object) -> None:
        self.close()

    def _run_git(self, arguments: list[str]) -> tuple[int, bytes] | None:
        process: subprocess.Popen[bytes] | None = None
        try:
            process = subprocess.Popen(
                ["git", *arguments], cwd=self.service.project_root,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, **_process_options(),
            )
            stdout, _stderr = process.communicate(timeout=self.timeout_seconds)
        except (OSError, subprocess.TimeoutExpired):
            if process is not None:
                _terminate_process_tree(process)
            return None
        return process.returncode, stdout

    def head(self) -> str | None:
        if self._head is _UNSET:
            result = self._run_git(["rev-parse", "HEAD"])
            value = result[1].strip().decode("ascii", "replace") if result and result[0] == 0 else ""
            self._head = value if _engine().FULL_COMMIT.fullmatch(value) else None
        return self._head if isinstance(self._head, str) else None

    def commit_is_ancestor(self, commit: str) -> bool:
        current_head = self.head()
        if current_head is None or _engine().FULL_COMMIT.fullmatch(commit) is None:
            return False
        key = (current_head, commit)
        if key not in self._ancestry:
            result = self._run_git(["merge-base", "--is-ancestor", commit, current_head])
            self._ancestry[key] = bool(result and result[0] == 0)
        return self._ancestry[key]

    def _start(self) -> bool:
        if self._closed:
            return False
        if self._process is not None:
            return True
        try:
            self._process = subprocess.Popen(
                ["git", "cat-file", "--batch"], cwd=self.service.project_root,
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                **_process_options(),
            )
        except OSError:
            self._closed = True
        return self._process is not None

    @staticmethod
    def _read_exact(stream: Any, size: int) -> bytes | None:
        chunks: list[bytes] = []
        remaining = size
        while remaining:
            chunk = stream.read(remaining)
            if not chunk:
                return None
            chunks.append(chunk)
            remaining -= len(chunk)
        return b"".join(chunks)

    def _read_response(self) -> tuple[bool, bytes | None]:
        assert self._process is not None and self._process.stdout is not None
        header = self._process.stdout.readline().rstrip(b"\n")
        fields = header.rsplit(b" ", 2)
        if header.endswith(b" missing"):
            return True, None
        if len(fields) != 3 or fields[1] != b"blob" or not fields[2].isdigit():
            return False, None
        size = int(fields[2])
        if size > self.max_blob_bytes:
            return False, None
        payload = self._read_exact(self._process.stdout, size + 1)
        return (True, payload[:-1]) if payload is not None and payload.endswith(b"\n") else (False, None)

    def _abort(self) -> None:
        self._closed = True
        if self._process is not None:
            _terminate_process_tree(self._process)

    def blob_bytes(self, commit: str, relative: str) -> bytes | None:
        if _engine().FULL_COMMIT.fullmatch(commit) is None:
            return None
        try:
            canonical = self.service.evidence_path(relative).relative_to(self.service.project_root).as_posix()
        except ValueError:
            return None
        if "\n" in canonical or "\r" in canonical:
            return None
        with self._lock:
            if not self._start() or self._process is None or self._process.stdin is None:
                return None
            try:
                self._process.stdin.write(f"{commit}:{canonical}\n".encode())
                self._process.stdin.flush()
            except (BrokenPipeError, OSError):
                self._abort()
                return None
            responses: queue.Queue[tuple[bool, bytes | None]] = queue.Queue(maxsize=1)
            threading.Thread(target=lambda: responses.put(self._read_response()), daemon=True).start()
            try:
                valid, payload = responses.get(timeout=self.timeout_seconds)
            except queue.Empty:
                self._abort()
                return None
            if not valid:
                self._abort()
                return None
            return payload

    def close(self) -> None:
        if self._process is not None and self._process.poll() is None:
            try:
                assert self._process.stdin is not None
                self._process.stdin.close()
                self._process.wait(timeout=min(self.timeout_seconds, 1))
            except (OSError, subprocess.TimeoutExpired):
                _terminate_process_tree(self._process)
        self._closed = True


def _engine() -> Any:
    import agent_os_context_memory as engine

    return engine


def git(service: Any, *arguments: str) -> str | None:
    try:
        result = subprocess.run(
            ["git", *arguments], cwd=service.project_root, capture_output=True,
            text=True, timeout=10, check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    return result.stdout.strip() if result.returncode == 0 else None


def head(service: Any) -> str | None:
    engine = _engine()
    value = service.git("rev-parse", "HEAD")
    return value if isinstance(value, str) and engine.FULL_COMMIT.fullmatch(value) else None


def commit_is_ancestor(service: Any, commit: str) -> bool:
    engine = _engine()
    if not engine.FULL_COMMIT.fullmatch(commit):
        return False
    try:
        result = subprocess.run(
            ["git", "merge-base", "--is-ancestor", commit, "HEAD"],
            cwd=service.project_root, capture_output=True, text=True, timeout=10, check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    return result.returncode == 0


def commit_exists(service: Any, commit: str) -> bool:
    engine = _engine()
    if not engine.FULL_COMMIT.fullmatch(commit):
        return False
    try:
        result = subprocess.run(
            ["git", "cat-file", "-e", f"{commit}^{{commit}}"],
            cwd=service.project_root, capture_output=True, timeout=10, check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    return result.returncode == 0


def git_blob_bytes(service: Any, commit: str, relative: str) -> bytes | None:
    engine = _engine()
    if not engine.FULL_COMMIT.fullmatch(commit):
        return None
    try:
        path = service.evidence_path(relative)
        canonical = path.relative_to(service.project_root).as_posix()
        result = subprocess.run(
            ["git", "cat-file", "blob", f"{commit}:{canonical}"],
            cwd=service.project_root, capture_output=True, timeout=10, check=False,
        )
    except (OSError, subprocess.TimeoutExpired, ValueError):
        return None
    return result.stdout if result.returncode == 0 else None


def git_path_is_clean(service: Any, relative: str) -> bool:
    try:
        path = service.evidence_path(relative)
        canonical = path.relative_to(service.project_root).as_posix()
        checks = (
            ["git", "diff", "--quiet", "--no-ext-diff", "--", canonical],
            ["git", "diff", "--cached", "--quiet", "--no-ext-diff", "--", canonical],
        )
        for command in checks:
            result = subprocess.run(
                command, cwd=service.project_root, capture_output=True, timeout=10, check=False,
            )
            if result.returncode != 0:
                return False
    except (OSError, subprocess.TimeoutExpired, ValueError):
        return False
    return True


def committed_evidence_ref(service: Any, relative: str) -> tuple[dict[str, Any] | None, list[dict[str, Any]]]:
    engine = _engine()
    try:
        path = service.evidence_path(relative)
        canonical = path.relative_to(service.project_root).as_posix()
    except ValueError:
        return None, [{"code": "CONTEXT_EVIDENCE_PATH_UNSAFE", "path": relative}]
    if not path.is_file() or path.is_symlink():
        return None, [{"code": "CONTEXT_EVIDENCE_MISSING", "path": canonical}]
    current_head = service.head()
    if not current_head:
        return None, [{"code": "CONTEXT_EVIDENCE_COMMIT_UNAVAILABLE", "path": canonical}]
    blob = service.git_blob_bytes(current_head, canonical)
    if blob is None:
        return None, [{"code": "CONTEXT_EVIDENCE_NOT_COMMITTED", "path": canonical, "git_commit": current_head}]
    if not service.git_path_is_clean(canonical):
        return None, [{"code": "CONTEXT_EVIDENCE_UNCOMMITTED", "path": canonical, "git_commit": current_head}]
    return {"path": canonical, "sha256": engine.sha256_bytes(blob), "git_commit": current_head}, []


def validate_git_evidence_ref(
    service: Any,
    ref: dict[str, Any],
    *,
    require_current: bool,
) -> list[dict[str, Any]]:
    engine = _engine()
    relative = str(ref.get("path", ""))
    expected = str(ref.get("sha256", ""))
    commit = ref.get("git_commit")
    try:
        path = service.evidence_path(relative)
        canonical = path.relative_to(service.project_root).as_posix()
    except ValueError:
        return [{"code": "CONTEXT_EVIDENCE_PATH_UNSAFE", "path": relative}]
    if not engine.SHA256.fullmatch(expected):
        return [{"code": "CONTEXT_EVIDENCE_HASH_INVALID", "path": canonical}]
    if not isinstance(commit, str) or not engine.FULL_COMMIT.fullmatch(commit):
        return [{"code": "CONTEXT_EVIDENCE_COMMIT_REQUIRED", "path": canonical}]
    if not service.commit_exists(commit):
        return [{"code": "CONTEXT_EVIDENCE_COMMIT_MISSING", "path": canonical, "git_commit": commit}]
    if not service.commit_is_ancestor(commit):
        return [{"code": "CONTEXT_EVIDENCE_COMMIT_UNREACHABLE", "path": canonical, "git_commit": commit}]
    blob = service.git_blob_bytes(commit, canonical)
    if blob is None:
        return [{"code": "CONTEXT_EVIDENCE_PATH_NOT_IN_COMMIT", "path": canonical, "git_commit": commit}]
    actual = engine.sha256_bytes(blob)
    if actual != expected:
        return [{
            "code": "CONTEXT_EVIDENCE_GIT_HASH_MISMATCH",
            "path": canonical,
            "git_commit": commit,
            "expected": expected,
            "actual": actual,
        }]
    if not require_current:
        return []
    current_head = service.head()
    head_blob = service.git_blob_bytes(current_head, canonical) if current_head else None
    if head_blob is None or not path.is_file() or path.is_symlink():
        return [{"code": "CONTEXT_EVIDENCE_MISSING", "path": canonical}]
    if not service.git_path_is_clean(canonical):
        return [{"code": "CONTEXT_EVIDENCE_UNCOMMITTED", "path": canonical, "git_commit": current_head}]
    current = engine.sha256_bytes(head_blob)
    if current != expected:
        return [{
            "code": "CONTEXT_EVIDENCE_STALE",
            "path": canonical,
            "git_commit": commit,
            "expected": expected,
            "actual": current,
        }]
    return []


def find_reachable_evidence_commit(
    service: Any,
    relative: str,
    expected_sha256: str,
    preferred_commit: str | None = None,
) -> str | None:
    engine = _engine()
    try:
        path = service.evidence_path(relative)
        canonical = path.relative_to(service.project_root).as_posix()
    except ValueError:
        return None
    current_head = service.head()
    if not current_head or not engine.SHA256.fullmatch(expected_sha256):
        return None
    cache_key = (canonical, expected_sha256, current_head)
    if cache_key in service._legacy_evidence_cache:
        return service._legacy_evidence_cache[cache_key]
    candidates: list[str] = []
    if (
        isinstance(preferred_commit, str)
        and engine.FULL_COMMIT.fullmatch(preferred_commit)
        and service.commit_is_ancestor(preferred_commit)
    ):
        candidates.append(preferred_commit)
    history = service.git("log", "--format=%H", "HEAD", "--", canonical) or ""
    candidates.extend(commit for commit in history.splitlines() if commit not in candidates)
    for commit in candidates:
        blob = service.git_blob_bytes(commit, canonical)
        if blob is not None and engine.sha256_bytes(blob) == expected_sha256:
            service._legacy_evidence_cache[cache_key] = commit
            return commit
    service._legacy_evidence_cache[cache_key] = None
    return None


def normalize_remote(value: str) -> str:
    normalized = value.strip().lower().removesuffix(".git")
    if normalized.startswith("git@github.com:"):
        return normalized.split(":", 1)[1]
    if "github.com/" in normalized:
        return normalized.split("github.com/", 1)[1]
    return normalized


def current_remote_aliases(service: Any) -> set[str]:
    aliases = {
        service.normalize_remote(str(item))
        for item in service.binding().get("repository", {}).get("remote_aliases", [])
        if isinstance(item, str) and item
    }
    remotes = service.git("remote", "-v") or ""
    for line in remotes.splitlines():
        parts = line.split()
        if len(parts) >= 2:
            aliases.add(service.normalize_remote(parts[1]))
    return aliases
