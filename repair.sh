#!/usr/bin/env bash
# HIRBHIN COMMAND CENTER OS V20 — Repair Script
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$DIR"
echo "=== HIRBHIN REPAIR ==="
echo "Stopping containers..."
docker compose down 2>/dev/null || true
echo "Rebuilding..."
docker compose build --no-cache
echo "Starting..."
docker compose up -d
echo "Verifying..."
sleep 3
curl -s http://localhost:8010/api/health 2>/dev/null | python3 -m json.tool 2>/dev/null || echo "System may need manual intervention"
echo "Repair complete."
