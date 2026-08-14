"""Canonical governed reasoning service boundary."""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime
from pathlib import Path
from typing import Any

from governed_reasoning.authority import inspect_authority
from governed_reasoning.transactions import ReasoningTransactions


class GovernedReasoningService:
    """Keep future CLI and MCP adapters on one transaction implementation."""

    def __init__(
        self,
        agent_root: Path,
        *,
        authority_inspector: Callable[[Path], dict[str, Any]] = inspect_authority,
        now: Callable[[], datetime] | None = None,
    ) -> None:
        arguments = {} if now is None else {"now": now}
        self.transactions = ReasoningTransactions(agent_root, authority_inspector, **arguments)

    def plan_receipt(
        self,
        kind: str,
        receipt: Any,
        source_receipt_ids: list[str] | None = None,
        *,
        expiry_seconds: int = 900,
    ) -> dict[str, Any]:
        return self.transactions.plan(kind, receipt, source_receipt_ids or [], expiry_seconds)

    def apply_receipt(self, plan_id: str, *, confirm: bool = False) -> dict[str, Any]:
        return self.transactions.apply(plan_id, confirm)
