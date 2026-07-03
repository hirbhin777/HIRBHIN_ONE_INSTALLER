"""
HIRBHIN COMMAND CENTER OS V20 - Security Core
Provides authentication, authorization, and safety policies.
"""

import os
import re
import secrets
import hashlib
import time
import json
from pathlib import Path
from typing import Optional

DATA_DIR = Path(os.environ.get("HIRBHIN_DATA_DIR", "data"))
SECURITY_DIR = DATA_DIR / "security"
TOKENS_FILE = SECURITY_DIR / "tokens.json"
AUDIT_FILE = SECURITY_DIR / "audit.json"
EMERGENCY_FILE = SECURITY_DIR / "emergency.json"


def init_security():
    """Initialize security directories and files."""
    SECURITY_DIR.mkdir(parents=True, exist_ok=True)
    if not TOKENS_FILE.exists():
        _save_tokens({"admin": {"token": secrets.token_hex(32), "role": "admin", "created": time.time()}})
    if not AUDIT_FILE.exists():
        _save_audit([])
    if not EMERGENCY_FILE.exists():
        _save_emergency({"stopped": False, "stopped_at": None, "reason": None})


def get_admin_token() -> str:
    """Get the admin token (generates on first call)."""
    init_security()
    tokens = _load_tokens()
    return tokens.get("admin", {}).get("token", "")


def validate_token(token: str) -> bool:
    """Validate a token against stored tokens."""
    init_security()
    tokens = _load_tokens()
    for user_data in tokens.values():
        if user_data.get("token") == token:
            return True
    return False


def validate_command_token(token: str) -> bool:
    """Validate token for command gateway."""
    return validate_token(token)


def audit_event(event_type: str, details: dict, source: str = "system"):
    """Record an audit event."""
    init_security()
    audit = _load_audit()
    audit.append({
        "type": event_type,
        "details": details,
        "source": source,
        "timestamp": time.time(),
        "id": secrets.token_hex(8)
    })
    # Keep last 1000 events
    if len(audit) > 1000:
        audit = audit[-1000:]
    _save_audit(audit)


def is_emergency_stopped() -> bool:
    """Check if emergency stop is active."""
    init_security()
    data = _load_emergency()
    return data.get("stopped", False)


def activate_emergency_stop(reason: str = "Manual activation"):
    """Activate emergency stop."""
    init_security()
    _save_emergency({
        "stopped": True,
        "stopped_at": time.time(),
        "reason": reason
    })
    audit_event("emergency_stop", {"reason": reason}, "security")


def deactivate_emergency_stop():
    """Deactivate emergency stop."""
    init_security()
    _save_emergency({
        "stopped": False,
        "stopped_at": None,
        "reason": None
    })
    audit_event("emergency_stop_deactivated", {}, "security")


# ─── Regex patterns with word boundaries ─────────────────────
# Each entry is (compiled_regex, human_label)

BLOCKED_PATTERNS = [
    (re.compile(r"\bdelete[_ ]all[_ ]data\b"), "delete_all_data"),
    (re.compile(r"\bformat[_ ]disk\b"), "format_disk"),
    (re.compile(r"\bexfiltrate[_ ]data\b"), "exfiltrate_data"),
]

DANGEROUS_PATTERNS = [
    (re.compile(r"\bsudo\b"), "sudo"),
    (re.compile(r"\brm\s+-rf\b"), "rm -rf"),
    (re.compile(r"\bchmod\s+777\b"), "chmod 777"),
    (re.compile(r"\bshutdown\b"), "shutdown"),
    (re.compile(r"\breboot\b"), "reboot"),
    (re.compile(r"\bsystemctl\s+(stop|restart)\b"), "systemctl stop/restart"),
    (re.compile(r"\bkill\s+-9\b"), "kill -9"),
    (re.compile(r"\bdocker\s+rm\b"), "docker rm"),
    (re.compile(r"\bdocker\s+rmi\b"), "docker rmi"),
    (re.compile(r"\bdocker\s+volume\s+rm\b"), "docker volume rm"),
    (re.compile(r"\bdrop\s+table\b"), "drop table"),
    (re.compile(r"\bdelete\s+from\b"), "delete from"),
    (re.compile(r"\btruncate\b"), "truncate"),
]

EXTERNAL_PATTERNS = [
    (re.compile(r"\bsend[_ ]?email\b"), "send email"),
    (re.compile(r"\bsend[_ ]?whatsapp\b"), "send whatsapp"),
    (re.compile(r"\bpublish[_ ]?social\b"), "publish social"),
    (re.compile(r"\bmake[_ ]?payment\b"), "make payment"),
    (re.compile(r"\bpurchase\b"), "purchase"),
    (re.compile(r"\bcreate[_ ]?account\b"), "create account"),
    (re.compile(r"\bactivate[_ ]?workflow\b"), "activate workflow"),
    (re.compile(r"\buse[_ ]?credentials\b"), "use credentials"),
    (re.compile(r"\bemail\s+to\b"), "email to"),
    (re.compile(r"\bwhatsapp\s+to\b"), "whatsapp to"),
    (re.compile(r"\bpost\s+on\b"), "post on"),
    (re.compile(r"\btweet\b"), "tweet"),
    (re.compile(r"\bbuy\b"), "buy"),
    (re.compile(r"\bpay\s+for\b"), "pay for"),
    (re.compile(r"\bsubscribe\s+to\b"), "subscribe to"),
    (re.compile(r"\bsign\s+up\s+for\b"), "sign up for"),
    (re.compile(r"\bcontact\b"), "contact"),
    (re.compile(r"\breach\s+out\b"), "reach out"),
    (re.compile(r"\bsend\s+message\s+to\b"), "send message to"),
]


def assess_command_risk(command: str) -> dict:
    """Assess the risk level of a command using regex word boundaries."""
    cmd = command.lower()

    for pattern, label in BLOCKED_PATTERNS:
        if pattern.search(cmd):
            return {"level": "blocked", "requires_approval": True, "reason": f"Blocked action: {label}"}

    for pattern, label in DANGEROUS_PATTERNS:
        if pattern.search(cmd):
            return {"level": "high", "requires_approval": True, "reason": f"Dangerous pattern: {label}"}

    for pattern, label in EXTERNAL_PATTERNS:
        if pattern.search(cmd):
            return {"level": "medium", "requires_approval": True, "reason": f"External action: {label}"}

    return {"level": "low", "requires_approval": False, "reason": "Safe local action"}


def _load_tokens() -> dict:
    try:
        return json.loads(TOKENS_FILE.read_text())
    except Exception:
        return {}


def _save_tokens(tokens: dict):
    TOKENS_FILE.write_text(json.dumps(tokens, indent=2))


def _load_audit() -> list:
    try:
        return json.loads(AUDIT_FILE.read_text())
    except Exception:
        return []


def _save_audit(audit: list):
    AUDIT_FILE.write_text(json.dumps(audit, indent=2))


def _load_emergency() -> dict:
    try:
        return json.loads(EMERGENCY_FILE.read_text())
    except Exception:
        return {"stopped": False}


def _save_emergency(data: dict):
    EMERGENCY_FILE.write_text(json.dumps(data, indent=2))
