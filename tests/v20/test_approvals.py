"""V20 Test Suite — Approval System Tests"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from core.approvals.approval_system import (
    init_approvals, create_approval, get_approval,
    approve_action, reject_action, get_pending_approvals,
    get_approval_stats
)

def test_create_approval():
    """Test approval creation."""
    init_approvals()
    apr = create_approval(
        action="Delete file",
        agent="test_agent",
        module="operations",
        risk_level="high",
        approval_type="file_delete"
    )
    assert "id" in apr
    assert apr["status"] == "pending"
    print("PASS: create_approval")
    return True

def test_approve_action():
    """Test approval."""
    apr = create_approval(action="Test action", risk_level="medium")
    success = approve_action(apr["id"], "test_user", "Approved for testing")
    assert success is True
    found = get_approval(apr["id"])
    assert found["status"] == "approved"
    print("PASS: approve_action")
    return True

def test_reject_action():
    """Test rejection."""
    apr = create_approval(action="Bad action", risk_level="high")
    success = reject_action(apr["id"], "test_user", "Rejected for testing")
    assert success is True
    found = get_approval(apr["id"])
    assert found["status"] == "rejected"
    print("PASS: reject_action")
    return True

def test_pending_approvals():
    """Test pending approvals listing."""
    create_approval(action="Pending 1")
    create_approval(action="Pending 2")
    pending = get_pending_approvals()
    assert len(pending) >= 2
    print("PASS: pending_approvals")
    return True

def test_approval_stats():
    """Test approval statistics."""
    stats = get_approval_stats()
    assert "total" in stats
    assert "pending" in stats
    assert "approved" in stats
    assert "rejected" in stats
    print("PASS: approval_stats")
    return True

if __name__ == "__main__":
    tests = [test_create_approval, test_approve_action, test_reject_action,
             test_pending_approvals, test_approval_stats]
    passed = sum(1 for t in tests if t())
    print(f"\nResults: {passed}/{len(tests)} passed")
