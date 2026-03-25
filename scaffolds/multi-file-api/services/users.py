"""User service — business logic layer."""

from db.queries import query_user_by_id, query_all_users
from serializers import serialize_user


def get_user_by_id(user_id: int) -> dict | None:
    row = query_user_by_id(user_id)
    if not row:
        return None
    return serialize_user(row)


def list_users() -> list[dict]:
    rows = query_all_users()
    return [serialize_user(r) for r in rows]


# TODO: Add get_user_activity(user_id) function
# Follow the same pattern: query DB, serialize results
