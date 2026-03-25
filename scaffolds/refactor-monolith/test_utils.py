"""Tests for utils — imports from utils.py directly.
After refactoring, these imports MUST still work (backwards compatible).
"""

from utils import (
    hash_password, verify_password, create_session_token,
    validate_session_token, check_permissions,
    validate_email, validate_phone, validate_username,
    validate_password_strength, sanitize_input,
    format_currency, format_date, format_file_size,
    truncate_text, slugify,
)
from datetime import datetime, timezone, timedelta


# ─── Auth tests ───

def test_hash_password():
    h = hash_password("secret123")
    assert isinstance(h, str)
    assert len(h) > 20


def test_verify_password():
    h = hash_password("mypassword")
    assert verify_password("mypassword", h) is True
    assert verify_password("wrongpassword", h) is False


def test_session_token_roundtrip():
    token = create_session_token("user-42")
    result = validate_session_token(token)
    assert result["valid"] is True
    assert result["user_id"] == "user-42"


def test_invalid_session_token():
    result = validate_session_token("garbage")
    assert result["valid"] is False


def test_check_permissions():
    assert check_permissions("admin", "editor") is True
    assert check_permissions("viewer", "admin") is False
    assert check_permissions("superadmin", "superadmin") is True


# ─── Validation tests ───

def test_validate_email():
    assert validate_email("user@example.com") is True
    assert validate_email("not-an-email") is False
    assert validate_email("user@.com") is False


def test_validate_phone():
    assert validate_phone("+1234567890") is True
    assert validate_phone("(123) 456-7890") is True
    assert validate_phone("123") is False


def test_validate_username():
    ok, _ = validate_username("good_user")
    assert ok is True
    ok, msg = validate_username("ab")
    assert ok is False
    ok, msg = validate_username("bad user!")
    assert ok is False


def test_validate_password_strength():
    ok, _ = validate_password_strength("Str0ngPass")
    assert ok is True
    ok, msg = validate_password_strength("weak")
    assert ok is False


def test_sanitize_input():
    assert "<script>" not in sanitize_input("<script>alert('xss')</script>")
    assert sanitize_input("  hello  ") == "hello"


# ─── Formatting tests ───

def test_format_currency():
    assert format_currency(1234.56) == "$1,234.56"
    assert format_currency(1234.56, "EUR") == "€1,234.56"
    assert format_currency(1000, "JPY") == "¥1,000"


def test_format_file_size():
    assert format_file_size(500) == "500 B"
    assert format_file_size(1536) == "1.5 KB"
    assert format_file_size(2 * 1024 * 1024) == "2.0 MB"


def test_truncate_text():
    assert truncate_text("short") == "short"
    assert len(truncate_text("x" * 200, 100)) == 100


def test_slugify():
    assert slugify("Hello World!") == "hello-world"
    assert slugify("  Spaces  and---dashes  ") == "spaces-and-dashes"
