"""V20 Test Suite — ChatGPT Bridge Tests"""
import json
import urllib.request

API = "http://localhost:8010"

def test_bridge_status():
    """Test ChatGPT bridge status endpoint."""
    try:
        r = urllib.request.urlopen(f"{API}/chatgpt/status", timeout=5)
        data = json.loads(r.read())
        assert data["status"] == "active"
        assert "endpoint" in data
        print("PASS: bridge_status")
        return True
    except Exception as e:
        print(f"FAIL: bridge_status - {e}")
        return False

def test_bridge_command():
    """Test sending a command via ChatGPT bridge."""
    try:
        req = urllib.request.Request(
            f"{API}/chatgpt/command",
            data=json.dumps({
                "source": "chatgpt",
                "instruction": "System health check",
                "mode": "supervised"
            }).encode(),
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        r = urllib.request.urlopen(req, timeout=5)
        data = json.loads(r.read())
        assert data["status"] == "received"
        assert "command_id" in data
        print("PASS: bridge_command")
        return True
    except Exception as e:
        print(f"FAIL: bridge_command - {e}")
        return False

def test_bridge_test_endpoint():
    """Test the bridge test endpoint."""
    try:
        req = urllib.request.Request(
            f"{API}/chatgpt/test",
            data=b"{}",
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        r = urllib.request.urlopen(req, timeout=5)
        data = json.loads(r.read())
        assert data["test"] == "success"
        print("PASS: bridge_test_endpoint")
        return True
    except Exception as e:
        print(f"FAIL: bridge_test_endpoint - {e}")
        return False

if __name__ == "__main__":
    tests = [test_bridge_status, test_bridge_command, test_bridge_test_endpoint]
    passed = sum(1 for t in tests if t())
    print(f"\nResults: {passed}/{len(tests)} passed")
