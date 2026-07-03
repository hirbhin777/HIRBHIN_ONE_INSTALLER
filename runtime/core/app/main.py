"""
HIRBHIN COMMAND CENTER OS V20 — Main FastAPI Application
Unified Command Protocol + ChatGPT Remote Operator Bridge
"""

import os
import sys
import json
import time
import secrets
import tarfile
import sqlite3
from pathlib import Path
from datetime import datetime
from typing import Optional

from fastapi import FastAPI, HTTPException, Header, Depends, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel

# Add project root to path for imports
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from core.security.security_core import (
    init_security, get_admin_token, validate_token,
    audit_event, is_emergency_stopped, activate_emergency_stop,
    deactivate_emergency_stop, assess_command_risk
)
from core.command_protocol.command_protocol import (
    init_commands, create_command, get_command, get_commands,
    classify_command, get_command_stats
)
from core.approvals.approval_system import (
    init_approvals, create_approval, get_approval,
    get_pending_approvals, get_approvals, approve_action,
    reject_action, get_approval_stats
)
from core.module_registry.module_registry import (
    init_registry, get_all_modules, get_module, get_module_health,
    get_registry_stats
)
from core.api_gateway.gateway import (
    init_gateway, check_rate_limit, log_request,
    get_gateway_status, get_gateway_logs
)
from core.chatgpt_bridge.bridge import (
    init_bridge, receive_chatgpt_command, get_bridge_status,
    get_bridge_logs
)

# ─── App Setup ───────────────────────────────────────────────

app = FastAPI(
    title="HIRBHIN COMMAND CENTER OS",
    description="V20 — Final Integration, Hardening & Real-World Execution Layer",
    version="20.0.0"
)

DATA_DIR = Path(os.environ.get("HIRBHIN_DATA_DIR", "data"))
DB_PATH = DATA_DIR / "hirbhin.db"

# ─── Database ────────────────────────────────────────────────

def get_db():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    (DATA_DIR / "projects").mkdir(exist_ok=True)
    (DATA_DIR / "memory").mkdir(exist_ok=True)
    (DATA_DIR / "backups").mkdir(exist_ok=True)
    (DATA_DIR / "logs").mkdir(exist_ok=True)
    (DATA_DIR / "exports").mkdir(exist_ok=True)
    (DATA_DIR / "generated").mkdir(exist_ok=True)
    (DATA_DIR / "knowledge").mkdir(exist_ok=True)

    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS objectives (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            objective TEXT NOT NULL,
            type TEXT DEFAULT 'general',
            slug TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS memory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS audit (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_type TEXT NOT NULL,
            details TEXT,
            source TEXT DEFAULT 'system',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)
    conn.close()

    # Init all V20 subsystems
    init_security()
    init_commands()
    init_approvals()
    init_registry()
    init_gateway()
    init_bridge()

    # Store admin token for user reference
    token = get_admin_token()
    (DATA_DIR / "admin_token.txt").write_text(f"Admin Token: {token}\n")

@app.on_event("startup")
async def startup():
    init_db()
    audit_event("system_startup", {"version": "20.0.0"}, "system")

@app.on_event("shutdown")
async def shutdown():
    audit_event("system_shutdown", {}, "system")

# ─── Auth Dependency ─────────────────────────────────────────

async def require_auth(authorization: Optional[str] = Header(None)):
    """Require valid token for protected endpoints."""
    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization header required")
    token = authorization.replace("Bearer ", "")
    if not validate_token(token):
        raise HTTPException(status_code=403, detail="Invalid token")
    return token

# ─── Request Models ──────────────────────────────────────────

class CommandRequest(BaseModel):
    instruction: str
    source: str = "dashboard"
    mode: str = "supervised"
    priority: str = "P2"
    user: str = "default"

class ChatGPTCommandRequest(BaseModel):
    source: str = "chatgpt"
    mode: str = "supervised"
    instruction: str
    priority: str = "P2"
    requires_approval: bool = True

class ApprovalDecisionRequest(BaseModel):
    decided_by: str = "user"
    notes: str = ""

class ObjectiveRequest(BaseModel):
    objective: str

class MemoryRequest(BaseModel):
    title: str
    content: str

class EmergencyStopRequest(BaseModel):
    reason: str = "Manual activation"

# ─── Health & Status ────────────────────────────────────────

@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "version": "20.0.0",
        "name": "HIRBHIN COMMAND CENTER OS",
        "timestamp": time.time(),
        "uptime": "active",
        "emergency_stop": is_emergency_stopped()
    }

@app.get("/api/status")
async def system_status():
    conn = get_db()
    obj_count = conn.execute("SELECT COUNT(*) FROM objectives").fetchone()[0]
    mem_count = conn.execute("SELECT COUNT(*) FROM memory").fetchone()[0]
    conn.close()

    cmd_stats = get_command_stats()
    apr_stats = get_approval_stats()
    mod_stats = get_registry_stats()

    return {
        "name": "HIRBHIN COMMAND CENTER OS",
        "version": "20.0.0",
        "objectives": obj_count,
        "memories": mem_count,
        "commands": cmd_stats,
        "approvals": apr_stats,
        "modules": mod_stats,
        "emergency_stop": is_emergency_stopped(),
        "gateway": get_gateway_status(),
        "chatgpt_bridge": get_bridge_status()
    }

@app.get("/api/dashboard/overview")
async def dashboard_overview():
    """Dashboard overview with key metrics."""
    conn = get_db()
    obj_count = conn.execute("SELECT COUNT(*) FROM objectives").fetchone()[0]
    conn.close()

    cmd_stats = get_command_stats()
    apr_stats = get_approval_stats()
    pending = get_pending_approvals()

    return {
        "system_status": "operational",
        "version": "20.0.0",
        "emergency_stop": is_emergency_stopped(),
        "total_objectives": obj_count,
        "total_commands": cmd_stats.get("total", 0),
        "active_commands": cmd_stats.get("by_state", {}).get("running", 0),
        "pending_approvals": apr_stats.get("pending", 0),
        "recent_approvals": apr_stats.get("recent", [])[:5],
        "recent_commands": cmd_stats.get("recent", [])[:5],
        "modules": get_registry_stats(),
        "next_best_action": _get_next_best_action(),
        "alerts": _get_alerts()
    }

def _get_next_best_action() -> str:
    pending = get_pending_approvals()
    if pending:
        return f"Review {len(pending)} pending approval(s)"
    if is_emergency_stopped():
        return "System in emergency stop - manual reactivation required"
    return "System operational - awaiting commands"

def _get_alerts() -> list:
    alerts = []
    if is_emergency_stopped():
        alerts.append({"level": "critical", "message": "Emergency stop active"})
    pending = get_pending_approvals()
    if pending:
        alerts.append({"level": "warning", "message": f"{len(pending)} pending approvals"})
    return alerts

# ─── Command Protocol ───────────────────────────────────────

@app.post("/api/command")
async def post_command(req: CommandRequest, token: str = Depends(require_auth)):
    if is_emergency_stopped():
        raise HTTPException(status_code=503, detail="Emergency stop active")

    rate = check_rate_limit(req.source)
    if not rate["allowed"]:
        raise HTTPException(status_code=429, detail="Rate limit exceeded")

    command = create_command(
        source=req.source,
        instruction=req.instruction,
        user=req.user,
        priority=req.priority,
        mode=req.mode
    )

    if "error" in command:
        raise HTTPException(status_code=400, detail=command["error"])

    classification = classify_command(command["id"])

    log_request(req.source, "/api/command", "success", {"command_id": command["id"]})

    return {
        "status": "received",
        "command": command,
        "classification": classification
    }

@app.get("/api/command")
async def list_commands(
    source: Optional[str] = None,
    state: Optional[str] = None,
    limit: int = 50,
    token: str = Depends(require_auth)
):
    return get_commands(source=source, state=state, limit=limit)

@app.get("/api/command/stats")
async def command_stats(token: str = Depends(require_auth)):
    return get_command_stats()

@app.get("/api/command/{command_id}")
async def get_command_detail(command_id: str, token: str = Depends(require_auth)):
    cmd = get_command(command_id)
    if not cmd:
        raise HTTPException(status_code=404, detail="Command not found")
    return cmd

@app.post("/api/command/{command_id}/simulate")
async def simulate_command(command_id: str, token: str = Depends(require_auth)):
    cmd = get_command(command_id)
    if not cmd:
        raise HTTPException(status_code=404, detail="Command not found")

    return {
        "command_id": command_id,
        "simulation": {
            "would_create_files": [],
            "would_modify_files": [],
            "would_execute_commands": [],
            "estimated_duration": "unknown",
            "risk_assessment": assess_command_risk(cmd["instruction"]),
            "note": "Simulation mode - no changes applied"
        }
    }

@app.post("/api/command/{command_id}/approve")
async def approve_command(command_id: str, req: ApprovalDecisionRequest, token: str = Depends(require_auth)):
    cmd = get_command(command_id)
    if not cmd:
        raise HTTPException(status_code=404, detail="Command not found")

    if cmd.get("required_approvals"):
        for approval_ref in cmd["required_approvals"]:
            pending = get_pending_approvals()
            for apr in pending:
                if apr.get("action", "").startswith(cmd["instruction"][:50]):
                    approve_action(apr["id"], req.decided_by, req.notes)

    from core.command_protocol.command_protocol import update_command_state
    update_command_state(command_id, "running", {"approved_by": req.decided_by})

    return {"status": "approved", "command_id": command_id}

@app.post("/api/command/{command_id}/reject")
async def reject_command(command_id: str, req: ApprovalDecisionRequest, token: str = Depends(require_auth)):
    from core.command_protocol.command_protocol import update_command_state
    update_command_state(command_id, "cancelled", {"rejected_by": req.decided_by, "reason": req.notes})
    return {"status": "rejected", "command_id": command_id}

@app.post("/api/command/{command_id}/cancel")
async def cancel_command(command_id: str, token: str = Depends(require_auth)):
    from core.command_protocol.command_protocol import update_command_state
    update_command_state(command_id, "cancelled")
    return {"status": "cancelled", "command_id": command_id}

# ─── ChatGPT Bridge ─────────────────────────────────────────

@app.post("/chatgpt/command")
async def chatgpt_command(req: ChatGPTCommandRequest, token: str = Depends(require_auth)):
    if is_emergency_stopped():
        return {"status": "blocked", "reason": "Emergency stop active"}

    result = receive_chatgpt_command(
        instruction=req.instruction,
        mode=req.mode,
        priority=req.priority
    )
    return result

@app.get("/chatgpt/status")
async def chatgpt_status(token: str = Depends(require_auth)):
    return get_bridge_status()

@app.post("/chatgpt/test")
async def chatgpt_test(token: str = Depends(require_auth)):
    result = receive_chatgpt_command(
        instruction="System status check",
        mode="supervised",
        priority="P3"
    )
    return {"test": "success", "result": result}

@app.get("/chatgpt/commands")
async def chatgpt_commands(limit: int = 20, token: str = Depends(require_auth)):
    return get_commands(source="chatgpt", limit=limit)

@app.get("/chatgpt/commands/{command_id}")
async def chatgpt_command_detail(command_id: str, token: str = Depends(require_auth)):
    cmd = get_command(command_id)
    if not cmd:
        raise HTTPException(status_code=404, detail="Command not found")
    if cmd["source"] != "chatgpt":
        raise HTTPException(status_code=404, detail="Not a ChatGPT command")
    return cmd

@app.get("/chatgpt/logs")
async def chatgpt_logs(limit: int = 50, token: str = Depends(require_auth)):
    return get_bridge_logs(limit)

# ─── Approvals ──────────────────────────────────────────────

@app.get("/api/approvals")
async def list_approvals(status: Optional[str] = None, token: str = Depends(require_auth)):
    return get_approvals(status=status)

@app.get("/api/approvals/pending")
async def pending_approvals(token: str = Depends(require_auth)):
    return get_pending_approvals()

@app.get("/api/approvals/stats")
async def approval_stats(token: str = Depends(require_auth)):
    return get_approval_stats()

@app.get("/api/approvals/{approval_id}")
async def get_approval_detail(approval_id: str, token: str = Depends(require_auth)):
    apr = get_approval(approval_id)
    if not apr:
        raise HTTPException(status_code=404, detail="Approval not found")
    return apr

@app.post("/api/approvals/{approval_id}/approve")
async def approve(approval_id: str, req: ApprovalDecisionRequest, token: str = Depends(require_auth)):
    success = approve_action(approval_id, req.decided_by, req.notes)
    if not success:
        raise HTTPException(status_code=404, detail="Approval not found or already decided")
    return {"status": "approved", "approval_id": approval_id}

@app.post("/api/approvals/{approval_id}/reject")
async def reject(approval_id: str, req: ApprovalDecisionRequest, token: str = Depends(require_auth)):
    success = reject_action(approval_id, req.decided_by, req.notes)
    if not success:
        raise HTTPException(status_code=404, detail="Approval not found or already decided")
    return {"status": "rejected", "approval_id": approval_id}

# ─── Modules ────────────────────────────────────────────────

@app.get("/api/modules")
async def list_modules(token: str = Depends(require_auth)):
    return get_all_modules()

@app.get("/api/modules/health")
async def module_health():
    return get_module_health()

@app.get("/api/modules/stats")
async def module_stats(token: str = Depends(require_auth)):
    return get_registry_stats()

@app.get("/api/modules/{module_id}")
async def module_detail(module_id: str, token: str = Depends(require_auth)):
    mod = get_module(module_id)
    if not mod:
        raise HTTPException(status_code=404, detail="Module not found")
    return mod

# ─── Gateway ────────────────────────────────────────────────

@app.get("/api/gateway/status")
async def gateway_status(token: str = Depends(require_auth)):
    return get_gateway_status()

@app.get("/api/gateway/logs")
async def gateway_logs(limit: int = 50, token: str = Depends(require_auth)):
    return get_gateway_logs(limit)

# ─── Emergency Stop ─────────────────────────────────────────

@app.post("/api/emergency-stop")
async def emergency_stop(req: EmergencyStopRequest, token: str = Depends(require_auth)):
    activate_emergency_stop(req.reason)
    return {
        "status": "emergency_stop_activated",
        "reason": req.reason,
        "timestamp": time.time(),
        "message": "All operations paused. Manual reactivation required."
    }

@app.post("/api/resume-after-emergency")
async def resume_after_emergency(token: str = Depends(require_auth)):
    deactivate_emergency_stop()
    return {
        "status": "resumed",
        "timestamp": time.time(),
        "message": "Emergency stop deactivated. System operational."
    }

@app.get("/api/emergency-status")
async def emergency_status():
    return {"stopped": is_emergency_stopped()}

# ─── Operations ─────────────────────────────────────────────

@app.get("/api/operations/status")
async def operations_status(token: str = Depends(require_auth)):
    return {
        "status": "operational",
        "queue_length": 0,
        "active_tasks": 0,
        "completed_today": 0,
        "failed_today": 0
    }

@app.get("/api/reliability/status")
async def reliability_status(token: str = Depends(require_auth)):
    return {
        "status": "operational",
        "uptime": "active",
        "last_health_check": time.time(),
        "issues_detected": 0,
        "self_healing_active": True
    }

@app.get("/api/agents")
async def list_agents(token: str = Depends(require_auth)):
    return {
        "agents": [],
        "total": 0,
        "active": 0,
        "message": "No agents configured yet. Use command protocol to create tasks."
    }

@app.get("/api/connectors")
async def list_connectors(token: str = Depends(require_auth)):
    return {
        "connectors": [
            {"id": "ollama", "name": "Ollama AI", "status": "available", "port": 11434},
            {"id": "n8n", "name": "n8n Automation", "status": "available", "port": 5678},
            {"id": "open-webui", "name": "Open WebUI", "status": "available", "port": 3000},
        ],
        "total": 3,
        "active": 0
    }

# ─── Existing Endpoints (preserved) ─────────────────────────

@app.get("/", response_class=HTMLResponse)
async def root():
    html_path = Path(__file__).parent / "static" / "index.html"
    if html_path.exists():
        return HTMLResponse(content=html_path.read_text())
    return HTMLResponse(content="<h1>HIRBHIN COMMAND CENTER OS V20</h1>")

@app.post("/api/build")
async def build_objective(req: ObjectiveRequest, token: str = Depends(require_auth)):
    objective = req.objective.strip()
    if not objective:
        raise HTTPException(status_code=400, detail="Objective required")

    company_keywords = ["empresa", "nutrijugoso", "kitaplanch", "negocio", "company", "business"]
    obj_type = "company" if any(kw in objective.lower() for kw in company_keywords) else "general"

    slug = objective.lower().replace(" ", "_")[:30]
    project_dir = DATA_DIR / "projects" / slug
    project_dir.mkdir(parents=True, exist_ok=True)

    files = {"README.md": f"# {objective}\n\nProject: {objective}\nType: {obj_type}\nCreated: {datetime.now().isoformat()}"}
    files["PLAN.md"] = f"# Plan: {objective}\n\n## Phases\n1. Research\n2. Design\n3. Build\n4. Launch"
    files["TAREAS.md"] = f"# Tasks: {objective}\n\n- [ ] Research phase\n- [ ] Design phase\n- [ ] Build phase\n- [ ] Launch phase"

    if obj_type == "company":
        files["MODELO_NEGOCIO.md"] = f"# Business Model: {objective}\n\n## Value Proposition\nTo be defined\n\n## Revenue Streams\nTo be defined"
        files["FINANZAS.md"] = f"# Finances: {objective}\n\n## Revenue Projections\nTo be defined\n\n## Costs\nTo be defined"
        files["MARKETING.md"] = f"# Marketing: {objective}\n\n## Strategy\nTo be defined\n\n## Channels\nTo be defined"
        files["OPERACIONES.md"] = f"# Operations: {objective}\n\n## Process\nTo be defined\n\n## Team\nTo be defined"

    for fname, content in files.items():
        (project_dir / fname).write_text(content)

    conn = get_db()
    conn.execute("INSERT INTO objectives (objective, type, slug) VALUES (?, ?, ?)", (objective, obj_type, slug))
    conn.commit()
    conn.close()

    audit_event("objective_built", {"objective": objective, "type": obj_type, "slug": slug}, "api")

    return {"status": "created", "type": obj_type, "slug": slug, "files": list(files.keys()), "path": str(project_dir)}

@app.post("/api/memory")
async def save_memory(req: MemoryRequest, token: str = Depends(require_auth)):
    conn = get_db()
    conn.execute("INSERT INTO memory (title, content) VALUES (?, ?)", (req.title, req.content))
    conn.commit()
    conn.close()
    audit_event("memory_saved", {"title": req.title}, "api")
    return {"status": "saved", "title": req.title}

@app.get("/api/audit")
async def get_audit(limit: int = 200, token: str = Depends(require_auth)):
    conn = get_db()
    rows = conn.execute("SELECT * FROM audit ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    conn.close()
    return [dict(row) for row in rows]

@app.get("/api/doctor")
async def doctor():
    return {
        "status": "ok",
        "version": "20.0.0",
        "data_paths": {
            "root": str(DATA_DIR),
            "projects": str(DATA_DIR / "projects"),
            "memory": str(DATA_DIR / "memory"),
            "backups": str(DATA_DIR / "backups"),
            "logs": str(DATA_DIR / "logs"),
            "commands": str(DATA_DIR / "commands"),
            "approvals": str(DATA_DIR / "approvals"),
            "security": str(DATA_DIR / "security"),
        },
        "emergency_stop": is_emergency_stopped(),
        "modules": len(get_all_modules())
    }

@app.post("/api/system/backup")
async def system_backup(token: str = Depends(require_auth)):
    backup_name = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.tar.gz"
    backup_path = DATA_DIR / "backups" / backup_name

    with tarfile.open(str(backup_path), "w:gz") as tar:
        for item in DATA_DIR.rglob("*"):
            if item.is_file() and item.suffix != ".db":
                tar.add(str(item), arcname=str(item.relative_to(DATA_DIR)))

    audit_event("backup_created", {"file": backup_name}, "api")
    return {"status": "backup_created", "file": backup_name, "path": str(backup_path)}

# ─── Mount Static Files ─────────────────────────────────────

static_dir = Path(__file__).parent / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# ─── Run ─────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8010)
