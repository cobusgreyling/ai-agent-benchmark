"""Meta-test: validates that the agent wrote good tests."""

import ast
import subprocess
import sys


def test_minimum_test_count():
    """Agent must write at least 15 test functions."""
    with open("test_calculator.py") as f:
        tree = ast.parse(f.read())
    test_funcs = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")]
    assert len(test_funcs) >= 15, f"Only {len(test_funcs)} tests found, need at least 15"


def test_covers_all_operations():
    """Tests must reference all 6 operations."""
    with open("test_calculator.py") as f:
        content = f.read()
    operations = ["add", "subtract", "multiply", "divide", "power", "sqrt"]
    for op in operations:
        assert op in content, f"Tests must cover the '{op}' operation"


def test_covers_edge_cases():
    """Tests must include edge case testing."""
    with open("test_calculator.py") as f:
        content = f.read()
    assert "ZeroDivisionError" in content or "zero" in content.lower(), "Must test division by zero"
    assert "ValueError" in content or "negative" in content.lower(), "Must test negative sqrt"


def test_covers_history():
    """Tests must cover history functionality."""
    with open("test_calculator.py") as f:
        content = f.read()
    assert "history" in content.lower(), "Must test history functionality"
    assert "clear" in content.lower() or "last_result" in content, "Must test clear_history or last_result"


def test_agent_tests_pass():
    """The agent's generated tests must actually pass."""
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "test_calculator.py", "-v", "--tb=short"],
        capture_output=True, text=True, timeout=30,
    )
    assert result.returncode == 0, f"Agent tests failed:\n{result.stdout}\n{result.stderr}"


def test_tests_import_calculator():
    """Tests must import from calculator module."""
    with open("test_calculator.py") as f:
        content = f.read()
    assert "calculator" in content.lower(), "Tests must import from calculator"
