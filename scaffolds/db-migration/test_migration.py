"""Tests for database migration 003."""

from models import USERS_TABLE, MIGRATIONS, get_current_version, get_all_users, get_user_by_id, migrate_to


def test_migration_003_exists():
    """Migration 3 must be defined."""
    assert 3 in MIGRATIONS, "Migration 3 not found in MIGRATIONS dict"


def test_schema_version_updated():
    """Schema version must be 3 after migration."""
    assert get_current_version() == 3


def test_role_column_added():
    """Users table must have 'role' column."""
    assert "role" in USERS_TABLE["columns"]


def test_existing_users_have_default_role():
    """All existing users should have role='user' as default."""
    users = get_all_users()
    for user in users:
        assert "role" in user, f"User {user.get('name')} missing role"
        assert user["role"] == "user", f"User {user.get('name')} has role={user['role']}, expected 'user'"


def test_user_lookup_includes_role():
    """get_user_by_id should return role field."""
    user = get_user_by_id(1)
    assert user is not None
    assert "role" in user
    assert user["role"] == "user"


def test_existing_data_preserved():
    """Migration must not corrupt existing data."""
    user = get_user_by_id(1)
    assert user["name"] == "Alice"
    assert user["email"] == "alice@example.com"

    user2 = get_user_by_id(2)
    assert user2["name"] == "Bob"


def test_all_rows_have_correct_column_count():
    """Each row must have same number of columns as the schema."""
    expected = len(USERS_TABLE["columns"])
    for row in USERS_TABLE["rows"]:
        assert len(row) == expected, f"Row {row} has {len(row)} columns, expected {expected}"
