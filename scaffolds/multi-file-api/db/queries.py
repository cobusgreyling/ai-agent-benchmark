"""Database queries — mock data layer."""

USERS = [
    {"id": 1, "name": "Alice Johnson", "email": "alice@example.com", "role": "admin"},
    {"id": 2, "name": "Bob Smith", "email": "bob@example.com", "role": "user"},
    {"id": 3, "name": "Charlie Brown", "email": "charlie@example.com", "role": "user"},
]

ACTIVITY_LOG = [
    {"id": 1, "user_id": 1, "action": "login", "timestamp": "2024-01-15T10:30:00Z", "details": "Login from 192.168.1.1"},
    {"id": 2, "user_id": 1, "action": "update_profile", "timestamp": "2024-01-15T11:00:00Z", "details": "Changed email address"},
    {"id": 3, "user_id": 1, "action": "create_post", "timestamp": "2024-01-15T14:20:00Z", "details": "Created post #42"},
    {"id": 4, "user_id": 2, "action": "login", "timestamp": "2024-01-16T09:00:00Z", "details": "Login from 10.0.0.5"},
    {"id": 5, "user_id": 2, "action": "login", "timestamp": "2024-01-17T09:15:00Z", "details": "Login from 10.0.0.5"},
    {"id": 6, "user_id": 3, "action": "login", "timestamp": "2024-01-18T08:00:00Z", "details": "Login from mobile app"},
]


def query_user_by_id(user_id: int) -> dict | None:
    return next((u for u in USERS if u["id"] == user_id), None)


def query_all_users() -> list[dict]:
    return USERS


# TODO: Add query_activity_by_user_id(user_id) function
# Return activity records filtered by user_id
