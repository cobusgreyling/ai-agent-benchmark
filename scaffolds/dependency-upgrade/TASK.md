# Task: Modernize Legacy Code

Upgrade `app_legacy.py` to use modern Python patterns:

1. Replace `open()/close()` with `with` context managers
2. Replace `%` string formatting with f-strings
3. Replace `os.path` operations with `pathlib.Path`
4. Keep all functions working exactly the same

## Instructions

1. Run tests: `python -m pytest test_upgrade.py -v`
2. Modernize the code patterns in `app_legacy.py`
3. All 7 tests must pass

Do not modify the test file.
