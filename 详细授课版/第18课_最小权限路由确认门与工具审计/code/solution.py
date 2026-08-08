"""第18课：最小权限、Preview/Approval/Execute、幂等与脱敏审计。"""

from __future__ import annotations

import hashlib
import json
import re
import threading
from dataclasses import dataclass


def redact(text: str) -> str:
    return re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "<EMAIL_REDACTED>", text)


@dataclass(frozen=True)
class Actor:
    actor_id: str
    role: str
    queue: str


class AccessController:
    def allowed(self, actor: Actor, action: str, order: dict[str, object]) -> bool:
        if actor.queue != order["queue"]:
            return False
        policy = {
            "support_rep": {"preview_refund"},
            "supervisor": {"preview_refund", "approve_refund", "execute_refund"},
        }
        return action in policy.get(actor.role, set())


class RefundWorkflow:
    def __init__(self) -> None:
        self.access = AccessController()
        self.previews: dict[str, dict[str, object]] = {}
        self.approvals: set[str] = set()
        self.transactions: dict[str, dict[str, object]] = {}
        self.consumed_previews: dict[str, dict[str, object]] = {}
        self.audit: list[dict[str, object]] = []
        self._lock = threading.Lock()

    def _record(self, event: str, actor: Actor, detail: str) -> None:
        self.audit.append({"actor_id": actor.actor_id, "detail": redact(detail), "event": event})

    def preview(self, actor: Actor, order: dict[str, object], amount: float, reason: str) -> dict[str, object]:
        if not self.access.allowed(actor, "preview_refund", order):
            raise PermissionError("DEFAULT_DENY")
        remaining = float(order["paid_amount"]) - float(order["refunded_amount"])
        if amount <= 0 or amount > remaining:
            raise ValueError("AMOUNT_OUT_OF_RANGE")
        source = f"{order['order_id']}|{amount:.2f}|{reason}|{actor.actor_id}"
        preview_id = "pv_" + hashlib.sha256(source.encode()).hexdigest()[:10]
        preview = {
            "amount": round(amount, 2),
            "order_id": order["order_id"],
            "preview_id": preview_id,
            "queue": order["queue"],
            "status": "pending_approval",
        }
        self.previews[preview_id] = preview
        self._record("preview_created", actor, f"{order['order_id']} customer={order['customer_email']}")
        return dict(preview)

    def approve(self, actor: Actor, preview_id: str) -> None:
        preview = self.previews.get(preview_id)
        if preview is None:
            raise KeyError("PREVIEW_NOT_FOUND")
        order_scope = {"queue": preview["queue"]}
        if not self.access.allowed(actor, "approve_refund", order_scope):
            raise PermissionError("APPROVAL_DENIED")
        self.approvals.add(preview_id)
        self._record("preview_approved", actor, preview_id)

    def execute(self, actor: Actor, preview_id: str, idempotency_key: str) -> dict[str, object]:
        preview = self.previews.get(preview_id)
        if preview is None:
            raise KeyError("PREVIEW_NOT_FOUND")
        order_scope = {"queue": preview["queue"]}
        if not self.access.allowed(actor, "execute_refund", order_scope):
            raise PermissionError("EXECUTION_DENIED")
        if preview_id not in self.approvals:
            raise PermissionError("APPROVAL_REQUIRED")
        with self._lock:
            consumed = self.consumed_previews.get(preview_id)
            if consumed is not None:
                if consumed["idempotency_key"] != idempotency_key:
                    raise PermissionError("PREVIEW_ALREADY_CONSUMED")
                return {**consumed["transaction"], "duplicate": True}
            fingerprint = f"{preview_id}|{idempotency_key}"
            transaction_id = "tx_" + hashlib.sha256(fingerprint.encode()).hexdigest()[:10]
            transaction = {
                "amount": preview["amount"],
                "order_id": preview["order_id"],
                "transaction_id": transaction_id,
            }
            self.transactions[transaction_id] = transaction
            self.consumed_previews[preview_id] = {
                "idempotency_key": idempotency_key,
                "transaction": transaction,
            }
            self._record("refund_executed", actor, transaction_id)
            return {**transaction, "duplicate": False}


def main() -> None:
    order = {"customer_email": "lin@example.com", "order_id": "A12", "paid_amount": 399.0, "queue": "cn-east", "refunded_amount": 100.0}
    rep = Actor("rep-7", "support_rep", "cn-east")
    supervisor = Actor("sup-2", "supervisor", "cn-east")
    workflow = RefundWorkflow()
    preview = workflow.preview(rep, order, 80.0, "damaged")
    workflow.approve(supervisor, preview["preview_id"])
    first = workflow.execute(supervisor, preview["preview_id"], "request-001")
    retry = workflow.execute(supervisor, preview["preview_id"], "request-001")
    output = {
        "audit": workflow.audit,
        "first_execution": first,
        "preview": preview,
        "retry": retry,
        "transaction_count": len(workflow.transactions),
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
