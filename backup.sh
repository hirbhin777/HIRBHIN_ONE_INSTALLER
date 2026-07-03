#!/usr/bin/env bash
# HIRBHIN COMMAND CENTER OS V20 — Backup Script
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$DIR"
echo "Creating backup..."
curl -s -X POST http://localhost:8010/api/system/backup 2>/dev/null | python3 -m json.tool 2>/dev/null || echo "System not reachable"
