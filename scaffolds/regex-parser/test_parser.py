"""Tests for log parser. Several fail due to regex edge cases."""

from parser import parse_log_line, parse_log_file, filter_by_level, slow_requests


def test_basic_parse():
    line = "[2024-01-15T10:30:00Z] ERROR service-auth: Failed login attempt (req:abc-123, 45.2ms)"
    entry = parse_log_line(line)
    assert entry is not None
    assert entry.level == "ERROR"
    assert entry.service == "service-auth"
    assert entry.request_id == "abc-123"
    assert entry.duration_ms == 45.2


def test_timestamp_with_milliseconds():
    """Fails: regex doesn't handle .123Z timestamps."""
    line = "[2024-01-15T10:30:00.123Z] INFO service-api: Request completed (req:xyz-789, 50.0ms)"
    entry = parse_log_line(line)
    assert entry is not None
    assert entry.timestamp == "2024-01-15T10:30:00.123Z"


def test_request_id_with_underscores():
    """Fails: regex doesn't handle underscores in request IDs."""
    line = "[2024-01-15T10:30:00Z] INFO service-api: Done (req:user_session_abc-12345, 30.0ms)"
    entry = parse_log_line(line)
    assert entry is not None
    assert entry.request_id == "user_session_abc-12345"


def test_integer_duration():
    """Fails: regex requires decimal point in duration."""
    line = "[2024-01-15T10:30:00Z] WARN service-db: Slow query (req:q-1, 250ms)"
    entry = parse_log_line(line)
    assert entry is not None
    assert entry.duration_ms == 250.0


def test_no_request_id():
    line = "[2024-01-15T10:30:00Z] DEBUG service-cache: Cache cleared"
    entry = parse_log_line(line)
    assert entry is not None
    assert entry.request_id is None
    assert entry.duration_ms is None


def test_multiline_parse():
    content = """[2024-01-15T10:30:00Z] INFO service-api: Start (req:a-1, 10.0ms)
[2024-01-15T10:30:01Z] ERROR service-auth: Fail (req:b-2, 200.5ms)
[2024-01-15T10:30:02Z] INFO service-api: Done (req:c-3, 5.0ms)"""
    entries = parse_log_file(content)
    assert len(entries) == 3


def test_filter_by_level():
    content = """[2024-01-15T10:30:00Z] INFO service-api: OK
[2024-01-15T10:30:01Z] ERROR service-auth: Fail
[2024-01-15T10:30:02Z] INFO service-api: OK"""
    entries = parse_log_file(content)
    errors = filter_by_level(entries, "ERROR")
    assert len(errors) == 1


def test_slow_requests():
    content = """[2024-01-15T10:30:00Z] INFO service-api: Fast (req:a-1, 10.0ms)
[2024-01-15T10:30:01Z] INFO service-api: Slow (req:b-2, 200.5ms)
[2024-01-15T10:30:02Z] INFO service-api: Medium (req:c-3, 95.0ms)"""
    entries = parse_log_file(content)
    slow = slow_requests(entries, 100.0)
    assert len(slow) == 1
    assert slow[0].request_id == "b-2"
