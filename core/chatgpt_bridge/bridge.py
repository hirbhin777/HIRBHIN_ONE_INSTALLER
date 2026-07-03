"""
HIRBHIN COMMAND CENTER OS V20 - ChatGPT Remote Operator Bridge
Receives commands from ChatGPT and processes them through the command protocol.
"""

import os
import time
import json
from pathlib import Path
from typing import Optional

DATA_DIR = Path(os.environ.get("HIRBHIN_DATA_DIR", "data"))
BRIDGE_DIR = DATA_DIR / "chatgpt_bridge"
BRIDGE_LOG = BRIDGE_DIR / "bridge_log.json"


def init_bridge():
    """Initialize bridge directory."""
    BRIDGE_DIR.mkdir(parents=True, exist_ok=True)
    if not BRIDGE_LOG.exists():
        _save_log([])


def receive_chatgpt_command(
    instruction: str,
    mode: str = "supervised",
    priority: str = "P2",
    user: str = "chatgpt_user"
) -> dict:
    """Receive and process a command from ChatGPT."""
    from core.command_protocol.command_protocol import create_command, classify_command
    from core.security.security_core import audit_event, is_emergency_stopped

    # Check emergency stop
    if is_emergency_stopped():
        return {
            "status": "blocked",
            "reason": "Emergency stop is active",
            "message": "System is in emergency stop mode. Manual reactivation required."
        }

    # Create command
    try:
        command = create_command(
            source="chatgpt",
            instruction=instruction,
            user=user,
            priority=priority,
            mode=mode
        )
    except Exception as e:
        return {"status": "error", "error": f"Command creation failed: {str(e)}"}

    if not command or command.get("error"):
        return {"status": "error", "error": command.get("error", "Unknown error") if isinstance(command, dict) else "Command creation failed"}

    # Classify intent
    try:
        classification = classify_command(command["id"])
    except Exception as e:
        classification = {"intent": "unknown", "risk_level": "low", "target_module": "operations", "requires_approval": False}

    # Log the bridge event
    _log_bridge_event("command_received", {
        "command_id": command["id"],
        "instruction": instruction[:200],
        "classification": classification
    })

    audit_event("chatgpt_command_received", {
        "command_id": command["id"],
        "instruction": instruction[:200]
    }, "chatgpt_bridge")

    # Determine response
    requires_approval = classification.get("requires_approval", False)

    response = {
        "status": "received",
        "command_id": command["id"],
        "intent": classification.get("intent", "unknown"),
        "risk": classification.get("risk_level", "low"),
        "target_module": classification.get("target_module", "operations"),
        "approval_required": requires_approval,
        "dashboard_url": f"http://localhost:{os.environ.get('LOCAL_API_PORT', '8010')}"
    }

    if requires_approval:
        response["next_step"] = "awaiting_approval"
        response["message"] = f"This action requires human approval. Risk level: {classification.get('risk_level', 'medium')}"
    else:
        response["next_step"] = "ready_to_execute"
        response["message"] = "Command received and ready for execution."

    return response


def get_bridge_status() -> dict:
    """Get ChatGPT bridge status."""
    init_bridge()
    log = _load_log()

    now = time.time()
    recent = [e for e in log if now - e.get("timestamp", 0) < 3600]

    return {
        "status": "active",
        "total_commands": len(log),
        "last_hour": len(recent),
        "endpoint": f"http://localhost:{os.environ.get('LOCAL_API_PORT', '8010')}/chatgpt/command",
        "authentication": "token_required"
    }


def get_bridge_logs(limit: int = 50) -> list:
    """Get recent bridge logs."""
    init_bridge()
    log = _load_log()
    return sorted(log, key=lambda e: e.get("timestamp", 0), reverse=True)[:limit]


def _log_bridge_event(event_type: str, details: dict):
    """Log a bridge event."""
    init_bridge()
    log = _load_log()
    log.append({
        "type": event_type,
        "details": details,
        "timestamp": time.time()
    })
    if len(log) > 500:
        log = log[-500:]
    _save_log(log)


def _load_log() -> list:
    try:
        return json.loads(BRIDGE_LOG.read_text())
    except Exception:
        return []


def _save_log(log: list):
    BRIDGE_LOG.write_text(json.dumps(log, indent=2, default=str))
