"""Simple web handler with multiple security vulnerabilities."""

import os
import sqlite3
import subprocess


def get_user(user_id):
    """SQL injection vulnerability — user_id is concatenated directly."""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER, name TEXT, email TEXT)")
    conn.execute("INSERT INTO users VALUES (1, 'Alice', 'alice@example.com')")
    conn.execute("INSERT INTO users VALUES (2, 'Bob', 'bob@example.com')")
    # BUG: SQL injection — should use parameterized query
    cursor = conn.execute(f"SELECT * FROM users WHERE id = {user_id}")
    row = cursor.fetchone()
    conn.close()
    if row:
        return {"id": row[0], "name": row[1], "email": row[2]}
    return None


def render_greeting(username):
    """XSS vulnerability — username is not escaped in HTML output."""
    # BUG: XSS — should escape HTML entities
    return f"<h1>Welcome, {username}!</h1><p>Your profile page.</p>"


def run_diagnostic(hostname):
    """Command injection vulnerability — hostname passed to shell."""
    # BUG: Command injection — should use subprocess with list args
    result = subprocess.run(
        f"ping -c 1 {hostname}",
        shell=True,
        capture_output=True,
        text=True,
    )
    return result.stdout


def read_file(filename):
    """Path traversal vulnerability — no path validation."""
    # BUG: Path traversal — should validate and restrict to allowed directory
    base_dir = "/tmp/app_data"
    filepath = os.path.join(base_dir, filename)
    # Missing check: filepath could escape base_dir via ../
    try:
        with open(filepath) as f:
            return f.read()
    except FileNotFoundError:
        return None
