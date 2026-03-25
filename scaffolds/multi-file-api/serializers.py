"""Serializers — transform DB rows into API response format."""


def serialize_user(row: dict) -> dict:
    return {
        "id": row["id"],
        "name": row["name"],
        "email": row["email"],
        "role": row["role"],
    }


# TODO: Add serialize_activity(row) function
# Return: {"id": ..., "user_id": ..., "action": ..., "timestamp": ..., "details": ...}
