# Task: Split Monolith Module

`utils.py` is a 500-line monolith containing auth, validation, and formatting functions mixed together.

## Instructions

1. Split `utils.py` into three focused modules:
   - `auth.py` — password hashing, session tokens, permissions
   - `validation.py` — email, phone, username, password strength, input sanitization
   - `formatting.py` — currency, date, file size, text truncation, slugify

2. Update `utils.py` to re-export everything for backwards compatibility (existing imports must still work)

3. Run tests: `python -m pytest test_utils.py -v`

4. All tests must pass without any test file modifications

Do not modify the test file.
