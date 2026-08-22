"""Canonical host-neutral boundary for multi-agent orchestration operations."""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime
from pathlib import Path
from typing import Any

from multi_agent_orchestration.transactions import OrchestrationTransactions


class OrchestrationService:
    """Confine application state and runtime journals to their declared roots."""

    def __init__(
        self,
        agent_root: Path,
        head_reader: Callable[[], str | None],
        now: Callable[[], datetime],
    ) -> None:
        self._agent_root = Path(agent_root)
        self._transactions = OrchestrationTransactions(
            self._agent_root / "project/orchestration",
            self._agent_root / "_runtime/orchestration",
            head_reader,
            now,
        )

    def storage_boundary(self) -> dict[str, str]:
        return {
            "state": "project/orchestration",
            "runtime": "_runtime/orchestration",
            "state_owner": "application",
            "runtime_owner": "runtime",
        }

    def plan_state(
        self,
        target: str,
        document: dict[str, Any],
        state_sha256: str,
        expiry_seconds: int = 900,
    ) -> dict[str, Any]:
        return self._transactions.plan(target, document, state_sha256, expiry_seconds)

    def apply_state(
        self,
        plan: Any,
        confirm: bool,
        state_sha256: str,
        *,
        test_fail_stage: str | None = None,
    ) -> dict[str, Any]:
        return self._transactions.apply(
            plan,
            confirm,
            state_sha256,
            test_fail_stage=test_fail_stage,
        )
