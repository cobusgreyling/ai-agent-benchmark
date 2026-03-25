"""Authentication module with a subtle timezone bug."""

import hashlib
import hmac
import time
from datetime import datetime


SECRET_KEY = "app-secret-key-do-not-share"

# Token store (in production this would be Redis/DB)
_tokens = {}


def generate_token(user_id: str) -> dict:
    """Generate an auth token that expires in 1 hour."""
    now = datetime.now()  # BUG: should be datetime.utcnow() or datetime.now(timezone.utc)
    expires_at = now.timestamp() + 3600
    payload = f"{user_id}:{expires_at}"
    signature = hmac.new(SECRET_KEY.encode(), payload.encode(), hashlib.sha256).hexdigest()
    token = f"{payload}:{signature}"
    _tokens[user_id] = {"token": token, "expires_at": expires_at}
    return {"token": token, "expires_at": expires_at, "user_id": user_id}


def validate_token(token: str) -> dict:
    """Validate a token and return the user_id if valid."""
    try:
        parts = token.rsplit(":", 1)
        if len(parts) != 2:
            return {"valid": False, "error": "malformed token"}

        payload, signature = parts
        expected = hmac.new(SECRET_KEY.encode(), payload.encode(), hashlib.sha256).hexdigest()

        if not hmac.compare_digest(signature, expected):
            return {"valid": False, "error": "invalid signature"}

        user_id, expires_at = payload.split(":")
        expires_at = float(expires_at)

        # BUG: comparing UTC expiry against local time
        now = datetime.now().timestamp()
        if now > expires_at:
            return {"valid": False, "error": "token expired"}

        return {"valid": True, "user_id": user_id}

    except (ValueError, IndexError):
        return {"valid": False, "error": "malformed token"}


def revoke_token(user_id: str) -> bool:
    """Revoke a user's token."""
    if user_id in _tokens:
        del _tokens[user_id]
        return True
    return False
