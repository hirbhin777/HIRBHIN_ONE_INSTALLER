#!/usr/bin/env bash
# HIRBHIN COMMAND CENTER OS V20 — Start Script
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$DIR"
echo "Starting HIRBHIN COMMAND CENTER OS V20..."
docker compose up -d
echo "System started. Dashboard: http://localhost:8010"
