"""
HIRBHIN COMMAND CENTER OS V20 - Module Registry
Central registry tracking all system modules, their status, and health.
"""

import os
import json
import time
from pathlib import Path
from typing import Optional

DATA_DIR = Path(os.environ.get("HIRBHIN_DATA_DIR", "data"))
REGISTRY_DIR = DATA_DIR / "module_registry"
REGISTRY_FILE = REGISTRY_DIR / "registry.json"

VALID_STATES = [
    "active", "ready", "partial", "simulated",
    "disabled", "broken", "deprecated", "archived"
]

# Default module definitions for V20
DEFAULT_MODULES = [
    {
        "id": "command_protocol",
        "name": "Unified Command Protocol",
        "version": "20.0.0",
        "state": "active",
        "description": "Receives, validates, classifies, routes, executes commands",
        "dependencies": ["security"],
        "endpoints": ["/api/command"],
        "dashboard_section": "Command Center",
        "config_required": [],
        "risk": "low",
        "health_check": "/api/modules/health",
        "responsible": "system",
        "documentation": "docs/UNIFIED_COMMAND_PROTOCOL.md",
        "last_tested": None
    },
    {
        "id": "security",
        "name": "Security Core",
        "version": "20.0.0",
        "state": "active",
        "description": "Authentication, authorization, safety policies, emergency stop",
        "dependencies": [],
        "endpoints": ["/api/security"],
        "dashboard_section": "Security",
        "config_required": ["COMMAND_GATEWAY_TOKEN"],
        "risk": "low",
        "health_check": "/api/modules/health",
        "responsible": "system",
        "documentation": "docs/V20_SECURITY_POLICY.md",
        "last_tested": None
    },
    {
        "id": "approvals",
        "name": "Approval System",
        "version": "20.0.0",
        "state": "active",
        "description": "Human approval workflow for risky operations",
        "dependencies": ["security"],
        "endpoints": ["/api/approvals"],
        "dashboard_section": "Approvals",
        "config_required": [],
        "risk": "low",
        "health_check": "/api/modules/health",
        "responsible": "system",
        "documentation": "docs/APPROVAL_SYSTEM.md",
        "last_tested": None
    },
    {
        "id": "module_registry",
        "name": "Module Registry",
        "version": "20.0.0",
        "state": "active",
        "description": "Central module tracking and health monitoring",
        "dependencies": [],
        "endpoints": ["/api/modules"],
        "dashboard_section": "Modules",
        "config_required": [],
        "risk": "low",
        "health_check": "/api/modules/health",
        "responsible": "system",
        "documentation": "docs/MODULE_REGISTRY.md",
        "last_tested": None
    },
    {
        "id": "api_gateway",
        "name": "Secure API Gateway",
        "version": "20.0.0",
        "state": "active",
        "description": "Token-authenticated local API gateway with rate limiting",
        "dependencies": ["security"],
        "endpoints": ["/api/gateway"],
        "dashboard_section": "API Gateway",
        "config_required": ["COMMAND_GATEWAY_TOKEN", "LOCAL_API_HOST", "LOCAL_API_PORT"],
        "risk": "low",
        "health_check": "/api/modules/health",
        "responsible": "system",
        "documentation": "docs/SECURE_API_GATEWAY.md",
        "last_tested": None
    },
    {
        "id": "chatgpt_bridge",
        "name": "ChatGPT Remote Operator Bridge",
        "version": "20.0.0",
        "state": "active",
        "description": "Bridge for receiving commands from ChatGPT",
        "dependencies": ["command_protocol", "security", "api_gateway"],
        "endpoints": ["/chatgpt/command", "/chatgpt/status"],
        "dashboard_section": "ChatGPT Bridge",
        "config_required": ["CHATGPT_BRIDGE_TOKEN"],
        "risk": "medium",
        "health_check": "/api/modules/health",
        "responsible": "system",
        "documentation": "docs/CHATGPT_BRIDGE.md",
        "last_tested": None
    },
    {
        "id": "dashboard",
        "name": "Unified Dashboard",
        "version": "20.0.0",
        "state": "active",
        "description": "Central command center dashboard",
        "dependencies": ["command_protocol", "approvals", "module_registry"],
        "endpoints": ["/", "/api/dashboard"],
        "dashboard_section": "Dashboard",
        "config_required": [],
        "risk": "low",
        "health_check": "/api/modules/health",
        "responsible": "system",
        "documentation": "docs/DASHBOARD.md",
        "last_tested": None
    },
    {
        "id": "operations",
        "name": "Operations Engine",
        "version": "20.0.0",
        "state": "partial",
        "description": "Task queue, scheduler, and operations management",
        "dependencies": ["command_protocol"],
        "endpoints": ["/api/operations"],
        "dashboard_section": "Operations Center",
        "config_required": [],
        "risk": "low",
        "health_check": "/api/modules/health",
        "responsible": "system",
        "documentation": "docs/OPERATIONS.md",
        "last_tested": None
    },
    {
        "id": "reliability",
        "name": "Reliability Engine",
        "version": "20.0.0",
        "state": "partial",
        "description": "Health monitoring, diagnostics, and self-healing",
        "dependencies": [],
        "endpoints": ["/api/reliability"],
        "dashboard_section": "Reliability Center",
        "config_required": [],
        "risk": "low",
        "health_check": "/api/modules/health",
        "responsible": "system",
        "documentation": "docs/RELIABILITY.md",
        "last_tested": None
    },
    {
        "id": "agents",
        "name": "Agent Governance",
        "version": "20.0.0",
        "state": "partial",
        "description": "AI agent lifecycle management and control",
        "dependencies": ["command_protocol", "approvals"],
        "endpoints": ["/api/agents"],
        "dashboard_section": "Agent Governance",
        "config_required": [],
        "risk": "medium",
        "health_check": "/api/modules/health",
        "responsible": "system",
        "documentation": "docs/AGENTS.md",
        "last_tested": None
    },
    {
        "id": "connectors",
        "name": "Connector Hub",
        "version": "20.0.0",
        "state": "partial",
        "description": "Integration connectors for external services",
        "dependencies": ["security", "approvals"],
        "endpoints": ["/api/connectors"],
        "dashboard_section": "Connector Marketplace",
        "config_required": [],
        "risk": "high",
        "health_check": "/api/modules/health",
        "responsible": "system",
        "documentation": "docs/CONNECTORS.md",
        "last_tested": None
    },
    {
        "id": "company_factory",
        "name": "Company Factory",
        "version": "20.0.0",
        "state": "partial",
        "description": "Business creation and management",
        "dependencies": ["command_protocol", "operations"],
        "endpoints": ["/api/companies"],
        "dashboard_section": "Company Factory",
        "config_required": [],
        "risk": "medium",
        "health_check": "/api/modules/health",
        "responsible": "system",
        "documentation": "docs/COMPANY_FACTORY.md",
        "last_tested": None
    },
    {
        "id": "sales",
        "name": "Sales Autopilot",
        "version": "20.0.0",
        "state": "partial",
        "description": "Sales pipeline and automation",
        "dependencies": ["company_factory"],
        "endpoints": ["/api/sales"],
        "dashboard_section": "Sales Autopilot",
        "config_required": [],
        "risk": "medium",
        "health_check": "/api/modules/health",
        "responsible": "system",
        "documentation": "docs/SALES.md",
        "last_tested": None
    },
    {
        "id": "finance",
        "name": "Finance Intelligence",
        "version": "20.0.0",
        "state": "partial",
        "description": "Financial tracking and analysis",
        "dependencies": ["company_factory"],
        "endpoints": ["/api/finance"],
        "dashboard_section": "Finance Command Center",
        "config_required": [],
        "risk": "medium",
        "health_check": "/api/modules/health",
        "responsible": "system",
        "documentation": "docs/FINANCE.md",
        "last_tested": None
    },
    {
        "id": "research",
        "name": "Research Engine",
        "version": "20.0.0",
        "state": "partial",
        "description": "Research and opportunity intelligence",
        "dependencies": ["command_protocol"],
        "endpoints": ["/api/research"],
        "dashboard_section": "Opportunity Intelligence",
        "config_required": [],
        "risk": "low",
        "health_check": "/api/modules/health",
        "responsible": "system",
        "documentation": "docs/RESEARCH.md",
        "last_tested": None
    },
    {
        "id": "knowledge",
        "name": "Knowledge Base",
        "version": "20.0.0",
        "state": "partial",
        "description": "Knowledge management and learning",
        "dependencies": [],
        "endpoints": ["/api/knowledge"],
        "dashboard_section": "Knowledge Center",
        "config_required": [],
        "risk": "low",
        "health_check": "/api/modules/health",
        "responsible": "system",
        "documentation": "docs/KNOWLEDGE.md",
        "last_tested": None
    },
    {
        "id": "personal_os",
        "name": "Personal Life OS",
        "version": "20.0.0",
        "state": "partial",
        "description": "Personal task and life management",
        "dependencies": ["command_protocol"],
        "endpoints": ["/api/personal"],
        "dashboard_section": "Personal Life OS",
        "config_required": [],
        "risk": "low",
        "health_check": "/api/modules/health",
        "responsible": "system",
        "documentation": "docs/PERSONAL_OS.md",
        "last_tested": None
    },
    {
        "id": "strategic_os",
        "name": "Strategic Empire OS",
        "version": "20.0.0",
        "state": "partial",
        "description": "Strategic planning and empire building",
        "dependencies": ["command_protocol", "company_factory", "finance"],
        "endpoints": ["/api/strategy"],
        "dashboard_section": "Strategic Empire OS",
        "config_required": [],
        "risk": "medium",
        "health_check": "/api/modules/health",
        "responsible": "system",
        "documentation": "docs/STRATEGIC_OS.md",
        "last_tested": None
    },
    {
        "id": "deployment",
        "name": "Deployment Center",
        "version": "20.0.0",
        "state": "partial",
        "description": "Deployment and release management",
        "dependencies": ["security"],
        "endpoints": ["/api/deployment"],
        "dashboard_section": "Deployment Center",
        "config_required": [],
        "risk": "high",
        "health_check": "/api/modules/health",
        "responsible": "system",
        "documentation": "docs/DEPLOYMENT.md",
        "last_tested": None
    },
]


def init_registry():
    """Initialize module registry."""
    REGISTRY_DIR.mkdir(parents=True, exist_ok=True)
    if not REGISTRY_FILE.exists():
        _save_registry(DEFAULT_MODULES)


def get_all_modules() -> list:
    """Get all registered modules."""
    init_registry()
    return _load_registry()


def get_module(module_id: str) -> Optional[dict]:
    """Get a specific module by ID."""
    init_registry()
    modules = _load_registry()
    for mod in modules:
        if mod["id"] == module_id:
            return mod
    return None


def update_module(module_id: str, updates: dict) -> bool:
    """Update a module's information."""
    init_registry()
    modules = _load_registry()
    for mod in modules:
        if mod["id"] == module_id:
            mod.update(updates)
            mod["last_updated"] = time.time()
            _save_registry(modules)
            return True
    return False


def get_module_health() -> list:
    """Get health status of all modules."""
    init_registry()
    modules = _load_registry()
    health = []
    for mod in modules:
        health.append({
            "id": mod["id"],
            "name": mod["name"],
            "state": mod["state"],
            "version": mod.get("version", "unknown"),
            "risk": mod.get("risk", "unknown"),
            "last_tested": mod.get("last_tested"),
        })
    return health


def get_registry_stats() -> dict:
    """Get registry statistics."""
    init_registry()
    modules = _load_registry()

    stats = {
        "total": len(modules),
        "by_state": {},
        "by_risk": {},
    }

    for mod in modules:
        state = mod.get("state", "unknown")
        stats["by_state"][state] = stats["by_state"].get(state, 0) + 1
        risk = mod.get("risk", "unknown")
        stats["by_risk"][risk] = stats["by_risk"].get(risk, 0) + 1

    return stats


def _load_registry() -> list:
    try:
        return json.loads(REGISTRY_FILE.read_text())
    except Exception:
        return DEFAULT_MODULES


def _save_registry(modules: list):
    REGISTRY_FILE.write_text(json.dumps(modules, indent=2))
