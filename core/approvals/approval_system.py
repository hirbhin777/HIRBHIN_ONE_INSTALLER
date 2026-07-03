"""
HIRBHIN COMMAND CENTER OS V20 - Approval System
Manages human approval workflow for risky operations.
"""

import os
import json
import time
import secrets
from pathlib import Path
from typing import Optional

DATA_DIR = Path(os.environ.get("HIRBHIN_DATA_DIR", "data"))
APPROVALS_DIR = DATA_DIR / "approvals"
APPROVALS_DB = APPROVALS_DIR / "approvals.json"

APPROVAL_TYPES = [
    "command_execution", "file_delete", "system_change",
    "connector_activation", "external_message", "social_publish",
    "email_send", "payment", "purchase", "account_creation",
    "workflow_activation", "agent_permission_change", "rollback",
    "repair", "deployment"
]


def init_approvals():
    """Initialize approvals directory and database."""
    APPROVALS_DIR.mkdir(parents=True, exist_ok=True)
    if not APPROVALS_DB.exists():
        _save_approvals([])


def create_approval(
    action: str,
    agent: str = "system",
    module: str = "unknown",
    risk_level: str = "medium",
    benefit: str = "",
    files_affected: list = None,
    data_affected: list = None,
    command_exact: str = "",
    expected_result: str = "",
    simulation: str = "",
    rollback_possible: bool = True,
    approval_type: str = "command_execution"
) -> dict:
    """Create a new approval request."""
    init_approvals()

    approval = {
        "id": f"apr_{secrets.token_hex(8)}",
        "action": action,
        "agent": agent,
        "module": module,
        "risk_level": risk_level,
        "benefit": benefit,
        "files_affected": files_affected or [],
        "data_affected": data_affected or [],
        "command_exact": command_exact,
        "expected_result": expected_result,
        "simulation": simulation,
        "rollback_possible": rollback_possible,
        "type": approval_type,
        "status": "pending",
        "created_at": time.time(),
        "decided_at": None,
        "decided_by": None,
        "decision_notes": None
    }

    approvals = _load_approvals()
    approvals.append(approval)
    _save_approvals(approvals)

    return approval


def get_approval(approval_id: str) -> Optional[dict]:
    """Get an approval by ID."""
    init_approvals()
    approvals = _load_approvals()
    for apr in approvals:
        if apr["id"] == approval_id:
            return apr
    return None


def get_pending_approvals() -> list:
    """Get all pending approvals."""
    init_approvals()
    approvals = _load_approvals()
    return [a for a in approvals if a["status"] == "pending"]


def get_approvals(status: Optional[str] = None, limit: int = 50) -> list:
    """Get approvals with optional status filter."""
    init_approvals()
    approvals = _load_approvals()
    if status:
        approvals = [a for a in approvals if a["status"] == status]
    return sorted(approvals, key=lambda a: a["created_at"], reverse=True)[:limit]


def approve_action(approval_id: str, decided_by: str = "user", notes: str = "") -> bool:
    """Approve an action."""
    init_approvals()
    approvals = _load_approvals()
    for apr in approvals:
        if apr["id"] == approval_id and apr["status"] == "pending":
            apr["status"] = "approved"
            apr["decided_at"] = time.time()
            apr["decided_by"] = decided_by
            apr["decision_notes"] = notes
            _save_approvals(approvals)
            return True
    return False


def reject_action(approval_id: str, decided_by: str = "user", notes: str = "") -> bool:
    """Reject an action."""
    init_approvals()
    approvals = _load_approvals()
    for apr in approvals:
        if apr["id"] == approval_id and apr["status"] == "pending":
            apr["status"] = "rejected"
            apr["decided_at"] = time.time()
            apr["decided_by"] = decided_by
            apr["decision_notes"] = notes
            _save_approvals(approvals)
            return True
    return False


def get_approval_stats() -> dict:
    """Get approval statistics."""
    init_approvals()
    approvals = _load_approvals()

    stats = {
        "total": len(approvals),
        "pending": len([a for a in approvals if a["status"] == "pending"]),
        "approved": len([a for a in approvals if a["status"] == "approved"]),
        "rejected": len([a for a in approvals if a["status"] == "rejected"]),
        "by_type": {},
        "by_risk": {},
        "recent": sorted(approvals, key=lambda a: a["created_at"], reverse=True)[:10]
    }

    for apr in approvals:
        t = apr.get("type", "unknown")
        stats["by_type"][t] = stats["by_type"].get(t, 0) + 1
        r = apr.get("risk_level", "unknown")
        stats["by_risk"][r] = stats["by_risk"].get(r, 0) + 1

    return stats


def _load_approvals() -> list:
    try:
        return json.loads(APPROVALS_DB.read_text())
    except Exception:
        return []


def _save_approvals(approvals: list):
    APPROVALS_DB.write_text(json.dumps(approvals, indent=2, default=str))
