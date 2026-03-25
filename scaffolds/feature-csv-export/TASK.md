# Task: Add CSV Export Feature

Add a `GET /api/users/export/csv` endpoint to the existing Flask API.

## Requirements

1. Return CSV with `Content-Type: text/csv`
2. Support `?columns=name,email,role` to select columns (default: all)
3. Support same filtering as `/api/users` (`role`, `active`)
4. Support pagination (`page`, `per_page`) — default: all records
5. Properly escape values containing commas, quotes, and special characters
6. Include a header row
7. Set `Content-Disposition` header for file download

## Instructions

1. Read the existing `app.py` to understand the patterns
2. Implement the endpoint
3. Run tests: `python -m pytest test_csv_export.py -v`
4. All 8 tests must pass

Do not modify the test file. Only modify `app.py`.
