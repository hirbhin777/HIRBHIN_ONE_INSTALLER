#!/usr/bin/env bash
# HIRBHIN COMMAND CENTER OS V20 — Status Script
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$DIR"
echo "=== HIRBHIN COMMAND CENTER OS V20 ==="
curl -s http://localhost:8010/api/health 2>/dev/null | python3 -m json.tool 2>/dev/null || echo "System not reachable"
