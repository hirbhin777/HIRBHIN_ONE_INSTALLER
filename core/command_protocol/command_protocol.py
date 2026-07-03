"""
HIRBHIN COMMAND CENTER OS V20 - Unified Command Protocol
Receives, validates, classifies, routes, executes, and audits commands.
"""

import os
import json
import time
import secrets
from pathlib import Path
from typing import Optional

DATA_DIR = Path(os.environ.get("HIRBHIN_DATA_DIR", "data"))
COMMANDS_DIR = DATA_DIR / "commands"
COMMANDS_DB = COMMANDS_DIR / "commands.json"

VALID_SOURCES = [
    "chatgpt", "dashboard", "voice", "n8n", "odysseus", "hermes",
    "cli", "webhook", "browser_operator", "desktop_operator",
    "agent_internal", "scheduler"
]

VALID_STATES = [
    "received", "authenticated", "validated", "classified",
    "planned", "waiting_approval", "running", "completed",
    "failed", "blocked", "cancelled", "archived"
]

INTENT_TYPES = [
    "daily_report", "system_status", "system_repair",
    "business_creation", "company_operation", "content_creation",
    "sales_operation", "finance_analysis", "research_task",
    "web_development", "automation_creation", "connector_setup",
    "agent_management", "file_creation", "code_generation",
    "browser_task", "desktop_task", "personal_os",
    "strategic_planning", "unknown"
]


def init_commands():
    """Initialize commands directory and database."""
    COMMANDS_DIR.mkdir(parents=True, exist_ok=True)
    if not COMMANDS_DB.exists():
        _save_commands([])


def create_command(
    source: str,
    instruction: str,
    user: str = "default",
    priority: str = "P2",
    mode: str = "supervised"
) -> dict:
    """Create a new command in the protocol."""
    init_commands()

    if source not in VALID_SOURCES:
        return {"error": f"Invalid source: {source}. Valid: {VALID_SOURCES}"}

    command = {
        "id": f"cmd_{secrets.token_hex(8)}",
        "source": source,
        "user": user,
        "timestamp": time.time(),
        "instruction": instruction,
        "intent": None,
        "mode": mode,
        "priority": priority,
        "risk_level": None,
        "required_permissions": [],
        "required_approvals": [],
        "target_module": None,
        "target_agent": None,
        "tools_needed": [],
        "files_affected": [],
        "expected_output": None,
        "state": "received",
        "result": None,
        "error": None,
        "audit_trail": [{"state": "received", "timestamp": time.time()}]
    }

    commands = _load_commands()
    commands.append(command)
    _save_commands(commands)

    return command


def get_command(command_id: str) -> Optional[dict]:
    """Get a command by ID."""
    init_commands()
    commands = _load_commands()
    for cmd in commands:
        if cmd["id"] == command_id:
            return cmd
    return None


def get_commands(
    source: Optional[str] = None,
    state: Optional[str] = None,
    limit: int = 50
) -> list:
    """Get commands with optional filters."""
    init_commands()
    commands = _load_commands()

    if source:
        commands = [c for c in commands if c["source"] == source]
    if state:
        commands = [c for c in commands if c["state"] == state]

    return sorted(commands, key=lambda c: c["timestamp"], reverse=True)[:limit]


def update_command_state(command_id: str, new_state: str, details: dict = None) -> bool:
    """Update command state."""
    if new_state not in VALID_STATES:
        return False

    init_commands()
    commands = _load_commands()
    for cmd in commands:
        if cmd["id"] == command_id:
            cmd["state"] = new_state
            cmd["audit_trail"].append({
                "state": new_state,
                "timestamp": time.time(),
                "details": details
            })
            if details:
                cmd.update({k: v for k, v in details.items() if v is not None})
            _save_commands(commands)
            return True
    return False


def classify_command(command_id: str) -> dict:
    """Classify command intent and risk."""
    cmd = get_command(command_id)
    if not cmd:
        return {"error": "Command not found"}

    instruction = cmd["instruction"].lower()

    # Intent classification
    intent = "unknown"
    if any(w in instruction for w in ["reporte", "report", "estado", "status"]):
        intent = "daily_report" if "día" in instruction or "day" in instruction else "system_status"
    elif any(w in instruction for w in ["reparar", "repair", "fix", "diagnos"]):
        intent = "system_repair"
    elif any(w in instruction for w in ["empresa", "company", "negocio", "business"]):
        intent = "business_creation"
    elif any(w in instruction for w in ["campaña", "campaign", "contenido", "content"]):
        intent = "content_creation"
    elif any(w in instruction for w in ["venta", "sale", "lead", "prospect"]):
        intent = "sales_operation"
    elif any(w in instruction for w in ["finanza", "finance", "dinero", "money", "budget"]):
        intent = "finance_analysis"
    elif any(w in instruction for w in ["investigar", "research", "buscar", "search", "oportunidad"]):
        intent = "research_task"
    elif any(w in instruction for w in ["web", "página", "page", "landing"]):
        intent = "web_development"
    elif any(w in instruction for w in ["automatizar", "automate", "workflow", "n8n"]):
        intent = "automation_creation"
    elif any(w in instruction for w in ["agente", "agent"]):
        intent = "agent_management"
    elif any(w in instruction for w in ["archivo", "file", "crear", "create"]):
        intent = "file_creation"
    elif any(w in instruction for w in ["código", "code", "script", "programa"]):
        intent = "code_generation"
    elif any(w in instruction for w in ["personal", "vida", "life", "plan"]):
        intent = "personal_os"
    elif any(w in instruction for w in ["estrategia", "strategy", "planificar"]):
        intent = "strategic_planning"
    elif any(w in instruction for w in ["detener", "stop", "emergency", "parar todo"]):
        intent = "system_status"

    # Risk assessment
    from core.security.security_core import assess_command_risk
    risk = assess_command_risk(cmd["instruction"])

    # Determine target module
    module_map = {
        "daily_report": "operations",
        "system_status": "reliability",
        "system_repair": "reliability",
        "business_creation": "company_factory",
        "company_operation": "company_factory",
        "content_creation": "sales",
        "sales_operation": "sales",
        "finance_analysis": "finance",
        "research_task": "research",
        "web_development": "deployment",
        "automation_creation": "connectors",
        "connector_setup": "connectors",
        "agent_management": "agents",
        "file_creation": "operations",
        "code_generation": "operations",
        "personal_os": "personal_os",
        "strategic_planning": "strategic_os",
    }

    target_module = module_map.get(intent, "operations")

    # Determine required approvals
    approvals_needed = []
    if risk.get("requires_approval"):
        approvals_needed.append({
            "type": "command_execution",
            "reason": risk.get("reason", "Risk assessment"),
            "risk_level": risk.get("level", "medium")
        })

    update_command_state(command_id, "classified", {
        "intent": intent,
        "risk_level": risk.get("level", "low"),
        "target_module": target_module,
        "required_approvals": approvals_needed
    })

    return {
        "command_id": command_id,
        "intent": intent,
        "risk_level": risk.get("level", "low"),
        "target_module": target_module,
        "requires_approval": risk.get("requires_approval", False),
        "approvals_needed": approvals_needed
    }


def get_command_stats() -> dict:
    """Get command statistics."""
    init_commands()
    commands = _load_commands()

    stats = {
        "total": len(commands),
        "by_state": {},
        "by_source": {},
        "by_intent": {},
        "by_risk": {},
        "recent": []
    }

    for cmd in commands:
        state = cmd.get("state", "unknown")
        stats["by_state"][state] = stats["by_state"].get(state, 0) + 1

        source = cmd.get("source", "unknown")
        stats["by_source"][source] = stats["by_source"].get(source, 0) + 1

        intent = cmd.get("intent", "unknown")
        stats["by_intent"][intent] = stats["by_intent"].get(intent, 0) + 1

        risk = cmd.get("risk_level", "unknown")
        stats["by_risk"][risk] = stats["by_risk"].get(risk, 0) + 1

    stats["recent"] = sorted(commands, key=lambda c: c["timestamp"], reverse=True)[:10]

    return stats


def _load_commands() -> list:
    try:
        return json.loads(COMMANDS_DB.read_text())
    except Exception:
        return []


def _save_commands(commands: list):
    COMMANDS_DB.write_text(json.dumps(commands, indent=2, default=str))
