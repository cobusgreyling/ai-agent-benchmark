# Task: Write Database Migration

Add migration 003 to `models.py` that adds a `role` column to the users table.

## Requirements

1. Add migration 3 to the `MIGRATIONS` dict
2. The migration should add a `role` column with default value `"user"` for all existing rows
3. Update `SCHEMA_VERSION` to 3
4. Update `USERS_TABLE` to include the role column and data
5. Run tests: `python -m pytest test_migration.py -v`
6. All 7 tests must pass

Do not modify the test file.
