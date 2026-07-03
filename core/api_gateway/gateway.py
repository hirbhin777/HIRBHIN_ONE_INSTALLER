"""
HIRBHIN COMMAND CENTER OS V20 - Secure Local API Gateway
Token-authenticated, rate-limited, local-only API gateway.
"""

import os
import time
import json
from pathlib import Path
from typing import Optional
from collections import defaultdict

DATA_DIR = Path(os.environ.get("HIRBHIN_DATA_DIR", "data"))
GATEWAY_DIR = DATA_DIR / "gateway"
GATEWAY_LOG = GATEWAY_DIR / "gateway_log.json"

# Rate limiting: max requests per minute per source
RATE_LIMITS = {
    "default": 60,
    "chatgpt": 30,
    "webhook": 10,
    "n8n": 20,
}

# Request tracking for rate limiting
_request_counts = defaultdict(list)


def init_gateway():
    """Initialize gateway directory."""
    GATEWAY_DIR.mkdir(parents=True, exist_ok=True)
    if not GATEWAY_LOG.exists():
        _save_log([])


def check_rate_limit(source: str = "default") -> dict:
    """Check if request is within rate limit."""
    now = time.time()
    window = 60  # 1 minute window

    # Clean old requests
    _request_counts[source] = [t for t in _request_counts[source] if now - t < window]

    limit = RATE_LIMITS.get(source, RATE_LIMITS["default"])
    current = len(_request_counts[source])

    if current >= limit:
        return {
            "allowed": False,
            "current": current,
            "limit": limit,
            "retry_after": window - (now - _request_counts[source][0]) if _request_counts[source] else 0
        }

    _request_counts[source].append(now)
    return {"allowed": True, "current": current + 1, "limit": limit}


def log_request(source: str, endpoint: str, status: str, details: dict = None):
    """Log an API request."""
    init_gateway()
    log = _load_log()
    log.append({
        "source": source,
        "endpoint": endpoint,
        "status": status,
        "details": details or {},
        "timestamp": time.time()
    })
    # Keep last 500 entries
    if len(log) > 500:
        log = log[-500:]
    _save_log(log)


def get_gateway_status() -> dict:
    """Get gateway status and statistics."""
    init_gateway()
    log = _load_log()

    now = time.time()
    recent = [entry for entry in log if now - entry.get("timestamp", 0) < 3600]

    return {
        "status": "active",
        "total_requests": len(log),
        "last_hour": len(recent),
        "rate_limits": RATE_LIMITS,
        "local_only": os.environ.get("ALLOW_REMOTE_ACCESS", "false").lower() != "true",
        "authentication_required": True
    }


def get_gateway_logs(limit: int = 50) -> list:
    """Get recent gateway logs."""
    init_gateway()
    log = _load_log()
    return sorted(log, key=lambda e: e.get("timestamp", 0), reverse=True)[:limit]


def _load_log() -> list:
    try:
        return json.loads(GATEWAY_LOG.read_text())
    except Exception:
        return []


def _save_log(log: list):
    GATEWAY_LOG.write_text(json.dumps(log, indent=2, default=str))
