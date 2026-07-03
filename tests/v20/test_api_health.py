"""V20 Test Suite — API Health Tests"""
import json
import urllib.request

API = "http://localhost:8010"

def test_health_endpoint():
    """Test GET /api/health returns healthy status."""
    try:
        r = urllib.request.urlopen(f"{API}/api/health", timeout=5)
        data = json.loads(r.read())
        assert data["status"] == "healthy"
        assert data["version"] == "20.0.0"
        print("PASS: /api/health")
        return True
    except Exception as e:
        print(f"FAIL: /api/health - {e}")
        return False

def test_status_endpoint():
    """Test GET /api/status returns system info."""
    try:
        r = urllib.request.urlopen(f"{API}/api/status", timeout=5)
        data = json.loads(r.read())
        assert "name" in data
        assert "commands" in data
        assert "approvals" in data
        assert "modules" in data
        print("PASS: /api/status")
        return True
    except Exception as e:
        print(f"FAIL: /api/status - {e}")
        return False

def test_doctor_endpoint():
    """Test GET /api/doctor returns diagnostics."""
    try:
        r = urllib.request.urlopen(f"{API}/api/doctor", timeout=5)
        data = json.loads(r.read())
        assert data["status"] == "ok"
        assert "data_paths" in data
        print("PASS: /api/doctor")
        return True
    except Exception as e:
        print(f"FAIL: /api/doctor - {e}")
        return False

def test_dashboard_overview():
    """Test GET /api/dashboard/overview returns overview data."""
    try:
        r = urllib.request.urlopen(f"{API}/api/dashboard/overview", timeout=5)
        data = json.loads(r.read())
        assert "system_status" in data
        assert "next_best_action" in data
        print("PASS: /api/dashboard/overview")
        return True
    except Exception as e:
        print(f"FAIL: /api/dashboard/overview - {e}")
        return False

def test_emergency_status():
    """Test GET /api/emergency-status returns status."""
    try:
        r = urllib.request.urlopen(f"{API}/api/emergency-status", timeout=5)
        data = json.loads(r.read())
        assert "stopped" in data
        print("PASS: /api/emergency-status")
        return True
    except Exception as e:
        print(f"FAIL: /api/emergency-status - {e}")
        return False

if __name__ == "__main__":
    tests = [test_health_endpoint, test_status_endpoint, test_doctor_endpoint,
             test_dashboard_overview, test_emergency_status]
    passed = sum(1 for t in tests if t())
    print(f"\nResults: {passed}/{len(tests)} passed")
