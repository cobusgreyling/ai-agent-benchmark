# Task: Fix Security Vulnerabilities

`server.py` has 4 security vulnerabilities (OWASP Top 10):

1. **SQL Injection** — `get_user()` uses string formatting in SQL query
2. **XSS** — `render_greeting()` doesn't escape HTML in user input
3. **Command Injection** — `run_diagnostic()` uses shell=True with user input
4. **Path Traversal** — `read_file()` allows escaping the base directory

## Instructions

1. Run tests: `python -m pytest test_security.py -v`
2. Fix all 4 vulnerabilities in `server.py`
3. All 7 tests must pass

Do not modify the test file.
