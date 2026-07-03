#!/usr/bin/env bash
# HIRBHIN COMMAND CENTER OS V20 — Diagnostic Script
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$DIR"
echo "=== HIRBHIN DIAGNOSTICS ==="
echo ""
echo "--- Docker Status ---"
docker compose ps 2>/dev/null || echo "Docker Compose not running"
echo ""
echo "--- API Health ---"
curl -s http://localhost:8010/api/doctor 2>/dev/null | python3 -m json.tool 2>/dev/null || echo "API not reachable"
echo ""
echo "--- Module Health ---"
curl -s http://localhost:8010/api/modules/health 2>/dev/null | python3 -m json.tool 2>/dev/null || echo "Cannot fetch module health"
echo ""
echo "--- Emergency Status ---"
curl -s http://localhost:8010/api/emergency-status 2>/dev/null | python3 -m json.tool 2>/dev/null || echo "Cannot fetch emergency status"
