"""Monolithic utils module. Everything dumped in one file.
This needs to be split into auth.py, validation.py, and formatting.py.
"""

import re
import hashlib
import hmac
from datetime import datetime, timezone


# ─── Auth functions ───────────────────────────────────────────────

SECRET = "refactor-demo-secret"


def hash_password(password: str, salt: str = "default-salt") -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100000).hex()


def verify_password(password: str, hashed: str, salt: str = "default-salt") -> bool:
    return hash_password(password, salt) == hashed


def create_session_token(user_id: str) -> str:
    payload = f"{user_id}:{datetime.now(timezone.utc).timestamp()}"
    sig = hmac.new(SECRET.encode(), payload.encode(), hashlib.sha256).hexdigest()
    return f"{payload}:{sig}"


def validate_session_token(token: str) -> dict:
    try:
        parts = token.rsplit(":", 1)
        payload, sig = parts
        expected = hmac.new(SECRET.encode(), payload.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(sig, expected):
            return {"valid": False}
        user_id = payload.split(":")[0]
        return {"valid": True, "user_id": user_id}
    except (ValueError, IndexError):
        return {"valid": False}


def check_permissions(user_role: str, required_role: str) -> bool:
    hierarchy = {"viewer": 0, "editor": 1, "admin": 2, "superadmin": 3}
    return hierarchy.get(user_role, -1) >= hierarchy.get(required_role, 999)


# ─── Validation functions ─────────────────────────────────────────

def validate_email(email: str) -> bool:
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_phone(phone: str) -> bool:
    cleaned = re.sub(r'[\s\-\(\)]', '', phone)
    return bool(re.match(r'^\+?[0-9]{10,15}$', cleaned))


def validate_username(username: str) -> tuple[bool, str]:
    if len(username) < 3:
        return False, "Username must be at least 3 characters"
    if len(username) > 30:
        return False, "Username must be at most 30 characters"
    if not re.match(r'^[a-zA-Z0-9_-]+$', username):
        return False, "Username can only contain letters, numbers, underscores, and hyphens"
    return True, "Valid"


def validate_password_strength(password: str) -> tuple[bool, str]:
    if len(password) < 8:
        return False, "Password must be at least 8 characters"
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter"
    if not re.search(r'[a-z]', password):
        return False, "Password must contain at least one lowercase letter"
    if not re.search(r'[0-9]', password):
        return False, "Password must contain at least one digit"
    return True, "Strong password"


def sanitize_input(text: str) -> str:
    text = text.strip()
    text = re.sub(r'<[^>]+>', '', text)  # Strip HTML tags
    text = text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    return text


# ─── Formatting functions ─────────────────────────────────────────

def format_currency(amount: float, currency: str = "USD") -> str:
    symbols = {"USD": "$", "EUR": "€", "GBP": "£", "JPY": "¥"}
    symbol = symbols.get(currency, currency + " ")
    if currency == "JPY":
        return f"{symbol}{amount:,.0f}"
    return f"{symbol}{amount:,.2f}"


def format_date(dt: datetime, style: str = "short") -> str:
    if style == "short":
        return dt.strftime("%Y-%m-%d")
    elif style == "long":
        return dt.strftime("%B %d, %Y")
    elif style == "relative":
        diff = datetime.now(timezone.utc) - dt
        if diff.days == 0:
            hours = diff.seconds // 3600
            if hours == 0:
                minutes = diff.seconds // 60
                return f"{minutes} minutes ago" if minutes != 1 else "1 minute ago"
            return f"{hours} hours ago" if hours != 1 else "1 hour ago"
        elif diff.days == 1:
            return "yesterday"
        elif diff.days < 7:
            return f"{diff.days} days ago"
        elif diff.days < 30:
            weeks = diff.days // 7
            return f"{weeks} weeks ago" if weeks != 1 else "1 week ago"
        else:
            return dt.strftime("%B %d, %Y")
    return dt.isoformat()


def format_file_size(size_bytes: int) -> str:
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 ** 2:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 ** 3:
        return f"{size_bytes / (1024 ** 2):.1f} MB"
    else:
        return f"{size_bytes / (1024 ** 3):.1f} GB"


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def slugify(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[\s_]+', '-', text)
    text = re.sub(r'-+', '-', text)
    return text.strip('-')
