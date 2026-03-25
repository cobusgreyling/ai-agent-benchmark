# Task: Fix Authentication Bug

One test is failing: `test_token_timezone_consistency`.

The `auth.py` module has a timezone handling bug. Tokens are generated using local time but should use UTC for consistency.

## Instructions

1. Run the tests: `python -m pytest test_auth.py -v`
2. Find the bug
3. Fix it
4. All tests must pass

Do not change the test file.
