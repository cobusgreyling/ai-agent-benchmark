"""Tests for modernized code patterns."""

import ast
import inspect
import json
import os
import tempfile
from app_legacy import read_config, write_log, format_user_report, process_data_files


def test_context_managers_used():
    """All file operations must use 'with' statements."""
    with open("app_legacy.py") as f:
        source = f.read()
    tree = ast.parse(source)
    # Count bare open() calls not inside 'with'
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            if isinstance(node.value, ast.Call):
                func = node.value.func
                if isinstance(func, ast.Name) and func.id == "open":
                    assert False, f"Line {node.lineno}: bare open() without 'with' context manager"


def test_fstrings_used():
    """String formatting must use f-strings, not % formatting."""
    with open("app_legacy.py") as f:
        source = f.read()
    assert '"%s"' not in source and "'%s'" not in source and '"%d"' not in source, \
        "Must use f-strings instead of % formatting"


def test_pathlib_used():
    """File path operations should use pathlib, not os.path."""
    with open("app_legacy.py") as f:
        source = f.read()
    assert "from pathlib" in source or "import pathlib" in source, \
        "Must use pathlib for path operations"


def test_read_config_works():
    """read_config must still work correctly."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        json.dump({"key": "value"}, f)
        path = f.name
    try:
        result = read_config(path)
        assert result == {"key": "value"}
    finally:
        os.unlink(path)


def test_write_log_works():
    """write_log must still work correctly."""
    with tempfile.TemporaryDirectory() as tmpdir:
        write_log(tmpdir, "test message")
        log_path = os.path.join(tmpdir, "app.log")
        assert os.path.exists(log_path)
        with open(log_path) as f:
            content = f.read()
        assert "test message" in content


def test_format_report_works():
    """format_user_report must still work correctly."""
    users = [
        {"name": "Alice", "email": "alice@test.com", "role": "admin"},
        {"name": "Bob", "email": "bob@test.com", "role": "user"},
    ]
    report = format_user_report(users)
    assert "Alice" in report
    assert "Bob" in report
    assert "Total users: 2" in report


def test_process_files_works():
    """process_data_files must still work correctly."""
    with tempfile.TemporaryDirectory() as indir, tempfile.TemporaryDirectory() as outdir:
        with open(os.path.join(indir, "test.json"), "w") as f:
            json.dump({"data": 123}, f)
        results = process_data_files(indir, outdir)
        assert len(results) == 1
        with open(results[0]) as f:
            data = json.load(f)
        assert data["data"] == 123
        assert data["processed"] is True
