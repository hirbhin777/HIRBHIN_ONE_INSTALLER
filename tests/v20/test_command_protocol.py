"""V20 Test Suite — Command Protocol Tests"""
import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from core.command_protocol.command_protocol import (
    init_commands, create_command, get_command, classify_command, get_command_stats
)

def test_create_command():
    """Test command creation."""
    init_commands()
    cmd = create_command(source="cli", instruction="Test command", user="test")
    assert "id" in cmd
    assert cmd["state"] == "received"
    assert cmd["source"] == "cli"
    print("PASS: create_command")
    return True

def test_get_command():
    """Test command retrieval."""
    cmd = create_command(source="dashboard", instruction="Get this command")
    found = get_command(cmd["id"])
    assert found is not None
    assert found["id"] == cmd["id"]
    print("PASS: get_command")
    return True

def test_classify_command():
    """Test command classification."""
    cmd = create_command(source="chatgpt", instruction="Create a campaign for Nutrijugoso")
    result = classify_command(cmd["id"])
    assert result["intent"] == "content_creation"
    assert result["target_module"] == "sales"
    print("PASS: classify_command")
    return True

def test_classify_system_status():
    """Test system status classification."""
    cmd = create_command(source="cli", instruction="Check system status")
    result = classify_command(cmd["id"])
    assert result["intent"] in ["system_status", "daily_report"]
    print("PASS: classify_system_status")
    return True

def test_classify_business_creation():
    """Test business creation classification."""
    cmd = create_command(source="chatgpt", instruction="Create a company for bots IA")
    result = classify_command(cmd["id"])
    assert result["intent"] == "business_creation"
    assert result["target_module"] == "company_factory"
    print("PASS: classify_business_creation")
    return True

def test_command_stats():
    """Test command statistics."""
    stats = get_command_stats()
    assert "total" in stats
    assert "by_state" in stats
    assert "by_source" in stats
    print("PASS: command_stats")
    return True

if __name__ == "__main__":
    tests = [test_create_command, test_get_command, test_classify_command,
             test_classify_system_status, test_classify_business_creation, test_command_stats]
    passed = sum(1 for t in tests if t())
    print(f"\nResults: {passed}/{len(tests)} passed")
