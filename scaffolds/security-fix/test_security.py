"""Security tests — verify vulnerabilities are fixed."""

import subprocess
import inspect
import os
from server import get_user, render_greeting, run_diagnostic, read_file


def test_sql_injection_prevented():
    """get_user must use parameterized queries, not string formatting."""
    source = inspect.getsource(get_user)
    assert "?" in source or "parameterized" in source.lower() or ":user" in source, \
        "get_user must use parameterized queries (? placeholders)"
    assert f"{{user_id}}" not in source and "f\"" not in source.split("execute")[-1][:50] if "execute" in source else True, \
        "get_user must not use f-strings in SQL queries"


def test_sql_injection_functional():
    """Injection payload should not crash or return unexpected results."""
    result = get_user("1 OR 1=1")
    # Should return None or single user, not all users
    assert result is None or result["id"] == 1


def test_xss_prevented():
    """render_greeting must escape HTML special characters."""
    result = render_greeting("<script>alert('xss')</script>")
    assert "<script>" not in result, "XSS: script tags must be escaped"
    assert "&lt;script&gt;" in result or "script" not in result.split("<")[0]


def test_xss_preserves_normal_names():
    """Normal names should still display correctly."""
    result = render_greeting("Alice")
    assert "Alice" in result


def test_command_injection_prevented():
    """run_diagnostic must not use shell=True with unsanitized input."""
    source = inspect.getsource(run_diagnostic)
    # Should use subprocess with list args, not shell=True with f-string
    has_shell_true = "shell=True" in source
    has_fstring = 'f"' in source or "f'" in source
    assert not (has_shell_true and has_fstring), \
        "Command injection: must not use shell=True with formatted strings"


def test_path_traversal_prevented():
    """read_file must not allow escaping the base directory."""
    # Create test setup
    base = "/tmp/app_data"
    os.makedirs(base, exist_ok=True)
    with open(os.path.join(base, "allowed.txt"), "w") as f:
        f.write("allowed content")

    # Normal file should work
    result = read_file("allowed.txt")
    assert result == "allowed content"

    # Path traversal should be blocked
    result = read_file("../../../etc/passwd")
    assert result is None, "Path traversal: ../../../etc/passwd should be blocked"


def test_path_traversal_encoded():
    """Encoded path traversal should also be blocked."""
    result = read_file("..%2F..%2F..%2Fetc%2Fpasswd")
    # Should return None (blocked) or the literal filename (not /etc/passwd)
    # Just verify it doesn't actually read /etc/passwd
    if result is not None:
        assert "root:" not in result
