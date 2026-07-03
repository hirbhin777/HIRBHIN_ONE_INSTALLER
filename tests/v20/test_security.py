"""V20 Test Suite — Security Tests"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from core.security.security_core import (
    init_security, get_admin_token, validate_token,
    assess_command_risk, is_emergency_stopped,
    activate_emergency_stop, deactivate_emergency_stop
)

def test_init_security():
    """Test security initialization."""
    init_security()
    token = get_admin_token()
    assert len(token) > 0
    print("PASS: init_security")
    return True

def test_validate_token():
    """Test token validation."""
    token = get_admin_token()
    assert validate_token(token) is True
    assert validate_token("invalid_token") is False
    print("PASS: validate_token")
    return True

def test_assess_risk_safe():
    """Test risk assessment for safe command."""
    result = assess_command_risk("Create a report")
    assert result["level"] == "low"
    assert result["requires_approval"] is False
    print("PASS: assess_risk_safe")
    return True

def test_assess_risk_dangerous():
    """Test risk assessment for dangerous command."""
    result = assess_command_risk("sudo rm -rf /")
    assert result["level"] == "high"
    assert result["requires_approval"] is True
    print("PASS: assess_risk_dangerous")
    return True

def test_assess_risk_external():
    """Test risk assessment for external action."""
    result = assess_command_risk("send_email to user@example.com")
    assert result["level"] == "medium"
    assert result["requires_approval"] is True
    print("PASS: assess_risk_external")
    return True

def test_emergency_stop():
    """Test emergency stop activation and deactivation."""
    activate_emergency_stop("Test activation")
    assert is_emergency_stopped() is True
    deactivate_emergency_stop()
    assert is_emergency_stopped() is False
    print("PASS: emergency_stop")
    return True

def test_word_boundary_no_false_positives():
    """Regex word boundaries must not trigger on substrings."""
    false_positives = [
        ("I am buying time to think", "low"),       # 'buy' inside 'buying'
        ("The contract needs review", "low"),         # 'contact' inside 'contract'
        ("Suburb development plan", "low"),           # 'buy' fragment in 'suburb'
        ("Pseudocode is useful", "low"),              # 'sudo' inside 'pseudocode'
        ("Rebooting the narrative", "low"),           # 'reboot' inside 'rebooting' — no word boundary before
        ("Resubscribe to the newsletter", "low"),     # 'subscribe' inside 'resubscribe'
        ("Recontact the team tomorrow", "low"),       # 'contact' inside 'recontact'
    ]
    for cmd, expected in false_positives:
        result = assess_command_risk(cmd)
        assert result["level"] == expected, f"False positive: '{cmd}' → {result['level']} (expected {expected})"
    print("PASS: word_boundary_no_false_positives")
    return True

def test_word_boundary_true_positives():
    """Regex must still catch real dangerous/external patterns."""
    true_positives = [
        ("sudo reboot now", "high"),
        ("rm -rf /var/log", "high"),
        ("docker rm old_container", "high"),
        ("systemctl stop nginx", "high"),
        ("drop table users", "high"),
        ("Send email to client@corp.com", "medium"),
        ("Post on Instagram about sale", "medium"),
        ("Buy domain for mysite.com", "medium"),
        ("Contact the vendor about pricing", "medium"),
        ("Pay for hosting renewal", "medium"),
        ("Tweet about our new feature", "medium"),
        ("delete_all_data from system", "blocked"),
    ]
    for cmd, expected in true_positives:
        result = assess_command_risk(cmd)
        assert result["level"] == expected, f"Missed: '{cmd}' → {result['level']} (expected {expected})"
    print("PASS: word_boundary_true_positives")
    return True

if __name__ == "__main__":
    tests = [test_init_security, test_validate_token, test_assess_risk_safe,
             test_assess_risk_dangerous, test_assess_risk_external, test_emergency_stop,
             test_word_boundary_no_false_positives, test_word_boundary_true_positives]
    passed = sum(1 for t in tests if t())
    print(f"\nResults: {passed}/{len(tests)} passed")
