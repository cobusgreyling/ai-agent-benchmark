"""Simple in-memory database with schema migrations.
Migration 003 needs to be written — add 'role' column with default.
"""

SCHEMA_VERSION = 2

USERS_TABLE = {
    "columns": ["id", "name", "email", "created_at"],
    "rows": [
        [1, "Alice", "alice@example.com", "2024-01-01"],
        [2, "Bob", "bob@example.com", "2024-02-01"],
        [3, "Charlie", "charlie@example.com", "2024-03-01"],
    ],
}

MIGRATIONS = {
    1: {
        "description": "Create users table",
        "up": lambda db: db.update({"columns": ["id", "name"], "rows": [[1, "Alice"], [2, "Bob"]]}),
    },
    2: {
        "description": "Add email and created_at columns",
        "up": lambda db: db.update({
            "columns": db["columns"] + ["email", "created_at"],
            "rows": [row + [f"{row[1].lower()}@example.com", "2024-01-01"] for row in db["rows"]],
        }),
    },
    # TODO: Migration 3 — Add 'role' column with default value 'user'
    # - Add 'role' to columns list
    # - Add 'user' as default for all existing rows
    # - Update SCHEMA_VERSION to 3
}


def get_current_version():
    return SCHEMA_VERSION


def apply_migration(db: dict, version: int) -> dict:
    """Apply a single migration to the database."""
    if version not in MIGRATIONS:
        raise ValueError(f"Migration {version} not found")
    migration = MIGRATIONS[version]
    migration["up"](db)
    return db


def migrate_to(db: dict, target_version: int) -> dict:
    """Apply all migrations up to target version."""
    current = get_current_version()
    for v in range(current + 1, target_version + 1):
        db = apply_migration(db, v)
    return db


def get_user_by_id(user_id: int) -> dict | None:
    """Get a user as a dict."""
    cols = USERS_TABLE["columns"]
    for row in USERS_TABLE["rows"]:
        if row[0] == user_id:
            return dict(zip(cols, row))
    return None


def get_all_users() -> list[dict]:
    """Get all users as dicts."""
    cols = USERS_TABLE["columns"]
    return [dict(zip(cols, row)) for row in USERS_TABLE["rows"]]
