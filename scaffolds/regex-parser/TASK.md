# Task: Fix Log Parser Regex

The log parser in `parser.py` has three regex bugs:

1. Timestamp pattern doesn't handle milliseconds (`2024-01-15T10:30:00.123Z`)
2. Request ID pattern doesn't handle underscores or longer IDs
3. Duration pattern doesn't handle integer values (no decimal point)

## Instructions

1. Run tests: `python -m pytest test_parser.py -v`
2. Fix the three regex patterns in `parser.py`
3. All 8 tests must pass

Do not modify the test file.
