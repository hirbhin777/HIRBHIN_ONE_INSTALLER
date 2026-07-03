#!/usr/bin/env bash
# HIRBHIN COMMAND CENTER OS V20 — Test Runner
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$DIR"

echo "=== HIRBHIN COMMAND CENTER OS V20 — TEST SUITE ==="
echo ""

# Unit tests (no API required)
echo "--- Unit Tests ---"
python3 -m pytest tests/v20/test_security.py -v 2>/dev/null || python3 tests/v20/test_security.py
python3 -m pytest tests/v20/test_command_protocol.py -v 2>/dev/null || python3 tests/v20/test_command_protocol.py
python3 -m pytest tests/v20/test_approvals.py -v 2>/dev/null || python3 tests/v20/test_approvals.py
python3 -m pytest tests/v20/test_modules.py -v 2>/dev/null || python3 tests/v20/test_modules.py

echo ""
echo "--- API Tests (requires running system) ---"
python3 -m pytest tests/v20/test_api_health.py -v 2>/dev/null || python3 tests/v20/test_api_health.py
python3 -m pytest tests/v20/test_chatgpt_bridge.py -v 2>/dev/null || python3 tests/v20/test_chatgpt_bridge.py
python3 -m pytest tests/v20/test_emergency_stop.py -v 2>/dev/null || python3 tests/v20/test_emergency_stop.py

echo ""
echo "=== Test suite complete ==="
