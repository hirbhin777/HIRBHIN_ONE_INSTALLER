#!/usr/bin/env bash
# HIRBHIN COMMAND CENTER OS V20 — Stop Script
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$DIR"
echo "Stopping HIRBHIN COMMAND CENTER OS V20..."
docker compose stop
echo "System stopped."
