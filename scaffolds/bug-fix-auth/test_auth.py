"""Tests for auth module. One test fails due to timezone handling."""

import time
from datetime import datetime, timezone
from auth import generate_token, validate_token, revoke_token


def test_generate_token():
    result = generate_token("user-123")
    assert "token" in result
    assert result["user_id"] == "user-123"
    assert result["expires_at"] > time.time()


def test_validate_valid_token():
    result = generate_token("user-456")
    validation = validate_token(result["token"])
    assert validation["valid"] is True
    assert validation["user_id"] == "user-456"


def test_validate_invalid_signature():
    result = generate_token("user-789")
    tampered = result["token"][:-5] + "xxxxx"
    validation = validate_token(tampered)
    assert validation["valid"] is False
    assert "signature" in validation["error"]


def test_validate_malformed_token():
    validation = validate_token("not-a-real-token")
    assert validation["valid"] is False


def test_token_uses_utc():
    """Token generation must use UTC, not local time.

    This test fails because generate_token uses datetime.now() (local)
    instead of datetime.now(timezone.utc).
    """
    import inspect
    source = inspect.getsource(generate_token)
    # The function should use UTC — datetime.now(timezone.utc) or datetime.utcnow()
    uses_utc = "timezone.utc" in source or "utcnow" in source
    uses_bare_now = "datetime.now()" in source  # bare now() without timezone = bug
    assert uses_utc, "generate_token must use UTC time (datetime.now(timezone.utc))"
    assert not uses_bare_now, "generate_token uses datetime.now() without timezone — this is a bug"


def test_revoke_token():
    generate_token("user-revoke")
    assert revoke_token("user-revoke") is True
    assert revoke_token("user-revoke") is False  # Already revoked


def test_revoke_nonexistent():
    assert revoke_token("user-nonexistent") is False
