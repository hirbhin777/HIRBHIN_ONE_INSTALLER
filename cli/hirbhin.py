#!/usr/bin/env python3
"""
HIRBHIN COMMAND CENTER OS V20 — CLI
Unified command-line interface for system management.
"""

import sys
import json
import os
import urllib.request
import urllib.error

API_BASE = os.environ.get("HIRBHIN_API", "http://localhost:8010")
TOKEN = os.environ.get("HIRBHIN_TOKEN", "")

def api_request(method, path, data=None):
    """Make an API request."""
    url = f"{API_BASE}{path}"
    headers = {"Content-Type": "application/json"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"

    req_data = json.dumps(data).encode() if data else None
    req = urllib.request.Request(url, data=req_data, headers=headers, method=method)

    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        print(f"Error: {e.code} - {e.read().decode()[:200]}")
        return None
    except Exception as e:
        print(f"Connection error: {e}")
        return None

def cmd_status():
    """Show system status."""
    r = api_request("GET", "/api/status")
    if r:
        print(f"=== HIRBHIN COMMAND CENTER OS V20 ===")
        print(f"Version: {r.get('name', 'Unknown')}")
        print(f"Objectives: {r.get('objectives', 0)}")
        print(f"Memories: {r.get('memories', 0)}")
        print(f"Commands: {r.get('commands', {}).get('total', 0)}")
        print(f"Pending Approvals: {r.get('approvals', {}).get('pending', 0)}")
        print(f"Modules: {r.get('modules', {}).get('total', 0)}")
        print(f"Emergency Stop: {'ACTIVE' if r.get('emergency_stop') else 'Inactive'}")
        print(f"API Gateway: {r.get('gateway', {}).get('status', 'Unknown')}")

def cmd_command(instruction):
    """Send a command."""
    r = api_request("POST", "/api/command", {
        "instruction": instruction,
        "source": "cli",
        "mode": "supervised"
    })
    if r:
        print(f"Command received: {r.get('command', {}).get('id', 'N/A')}")
        print(f"Intent: {r.get('classification', {}).get('intent', 'N/A')}")
        print(f"Risk: {r.get('classification', {}).get('risk_level', 'N/A')}")
        print(f"Target: {r.get('classification', {}).get('target_module', 'N/A')}")
        print(f"Approval Required: {r.get('classification', {}).get('requires_approval', False)}")

def cmd_approvals():
    """List pending approvals."""
    r = api_request("GET", "/api/approvals/pending")
    if r:
        if not r:
            print("No pending approvals.")
            return
        print(f"{'ID':<20} {'Action':<40} {'Risk':<10}")
        print("-" * 70)
        for a in r:
            print(f"{a['id']:<20} {a.get('action', 'N/A')[:40]:<40} {a.get('risk_level', 'N/A'):<10}")

def cmd_approve(approval_id):
    """Approve an action."""
    r = api_request("POST", f"/api/approvals/{approval_id}/approve", {
        "decided_by": "cli_user",
        "notes": "Approved via CLI"
    })
    if r and r.get("status") == "approved":
        print(f"Approved: {approval_id}")
    else:
        print(f"Failed to approve: {approval_id}")

def cmd_modules():
    """List modules."""
    r = api_request("GET", "/api/modules/health")
    if r:
        print(f"{'Module':<30} {'State':<12} {'Risk':<10}")
        print("-" * 52)
        for m in r:
            print(f"{m['name']:<30} {m['state']:<12} {m['risk']:<10}")

def cmd_health():
    """Run health check."""
    r = api_request("GET", "/api/doctor")
    if r:
        print(f"Status: {r.get('status', 'Unknown')}")
        print(f"Version: {r.get('version', 'Unknown')}")
        print(f"Modules: {r.get('modules', 0)}")
        print(f"Emergency Stop: {'ACTIVE' if r.get('emergency_stop') else 'Inactive'}")
        print("Data paths:")
        for k, v in r.get("data_paths", {}).items():
            print(f"  {k}: {v}")

def cmd_emergency_stop():
    """Activate emergency stop."""
    r = api_request("POST", "/api/emergency-stop", {"reason": "CLI activation"})
    if r:
        print("EMERGENCY STOP ACTIVATED")
        print("All operations paused. Use 'resume' to deactivate.")

def cmd_resume():
    """Deactivate emergency stop."""
    r = api_request("POST", "/api/resume-after-emergency")
    if r:
        print("Emergency stop deactivated. System operational.")

def cmd_bridge():
    """Show ChatGPT bridge status."""
    r = api_request("GET", "/chatgpt/status")
    if r:
        print(f"Bridge Status: {r.get('status', 'Unknown')}")
        print(f"Commands: {r.get('total_commands', 0)}")
        print(f"Endpoint: {r.get('endpoint', 'N/A')}")

def cmd_gateway():
    """Show API gateway status."""
    r = api_request("GET", "/api/gateway/status")
    if r:
        print(f"Gateway: {r.get('status', 'Unknown')}")
        print(f"Requests: {r.get('total_requests', 0)}")
        print(f"Local Only: {r.get('local_only', True)}")

def main():
    if len(sys.argv) < 2:
        print("HIRBHIN COMMAND CENTER OS V20")
        print("Usage: hirbhin <command> [args]")
        print()
        print("Commands:")
        print("  status          Show system status")
        print("  command <text>  Send a command")
        print("  approvals       List pending approvals")
        print("  approve <id>    Approve an action")
        print("  modules         List modules")
        print("  health          Run health check")
        print("  emergency-stop  Activate emergency stop")
        print("  resume          Deactivate emergency stop")
        print("  bridge          ChatGPT bridge status")
        print("  gateway         API gateway status")
        return

    cmd = sys.argv[1]
    args = sys.argv[2:]

    commands = {
        "status": cmd_status,
        "command": lambda: cmd_command(" ".join(args)) if args else print("Usage: hirbhin command <instruction>"),
        "approvals": cmd_approvals,
        "approve": lambda: cmd_approve(args[0]) if args else print("Usage: hirbhin approve <approval_id>"),
        "modules": cmd_modules,
        "health": cmd_health,
        "emergency-stop": cmd_emergency_stop,
        "resume": cmd_resume,
        "bridge": cmd_bridge,
        "gateway": cmd_gateway,
    }

    if cmd in commands:
        commands[cmd]()
    else:
        print(f"Unknown command: {cmd}")
        print("Run 'hirbhin' without arguments for help.")

if __name__ == "__main__":
    main()
