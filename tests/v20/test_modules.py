"""V20 Test Suite — Module Registry Tests"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from core.module_registry.module_registry import (
    init_registry, get_all_modules, get_module,
    get_module_health, get_registry_stats
)

def test_init_registry():
    """Test registry initialization."""
    init_registry()
    modules = get_all_modules()
    assert len(modules) > 0
    print("PASS: init_registry")
    return True

def test_get_module():
    """Test module retrieval."""
    mod = get_module("command_protocol")
    assert mod is not None
    assert mod["name"] == "Unified Command Protocol"
    print("PASS: get_module")
    return True

def test_module_health():
    """Test module health check."""
    health = get_module_health()
    assert len(health) > 0
    for h in health:
        assert "id" in h
        assert "state" in h
    print("PASS: module_health")
    return True

def test_registry_stats():
    """Test registry statistics."""
    stats = get_registry_stats()
    assert "total" in stats
    assert "by_state" in stats
    assert "by_risk" in stats
    print("PASS: registry_stats")
    return True

if __name__ == "__main__":
    tests = [test_init_registry, test_get_module, test_module_health, test_registry_stats]
    passed = sum(1 for t in tests if t())
    print(f"\nResults: {passed}/{len(tests)} passed")
