"""V20 Test Suite — Emergency Stop Tests"""
import json
import urllib.request

API = "http://localhost:8010"

def test_emergency_stop_activation():
    """Test emergency stop via API."""
    try:
        r = urllib.request.urlopen(f"{API}/api/emergency-stop", timeout=5)
        data = json.loads(r.read())
        assert data["status"] == "emergency_stop_activated"
        print("PASS: emergency_stop_activation")
        return True
    except Exception as e:
        print(f"FAIL: emergency_stop_activation - {e}")
        return False

def test_emergency_status_check():
    """Test emergency status after activation."""
    try:
        r = urllib.request.urlopen(f"{API}/api/emergency-status", timeout=5)
        data = json.loads(r.read())
        assert data["stopped"] is True
        print("PASS: emergency_status_check")
        return True
    except Exception as e:
        print(f"FAIL: emergency_status_check - {e}")
        return False

def test_resume_after_emergency():
    """Test resume after emergency stop."""
    try:
        r = urllib.request.urlopen(f"{API}/api/resume-after-emergency", timeout=5)
        data = json.loads(r.read())
        assert data["status"] == "resumed"
        print("PASS: resume_after_emergency")
        return True
    except Exception as e:
        print(f"FAIL: resume_after_emergency - {e}")
        return False

if __name__ == "__main__":
    tests = [test_emergency_stop_activation, test_emergency_status_check, test_resume_after_emergency]
    passed = sum(1 for t in tests if t())
    print(f"\nResults: {passed}/{len(tests)} passed")
