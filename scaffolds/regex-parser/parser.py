"""Log parser that extracts structured data from server logs.
The regex patterns have bugs — they miss edge cases.
"""

import re
from dataclasses import dataclass


@dataclass
class LogEntry:
    timestamp: str
    level: str
    service: str
    message: str
    request_id: str | None = None
    duration_ms: float | None = None


def parse_log_line(line: str) -> LogEntry | None:
    """Parse a single log line into a LogEntry.

    Expected format:
    [2024-01-15T10:30:00Z] ERROR service-auth: Failed login attempt (req:abc-123, 45.2ms)
    [2024-01-15T10:30:01Z] INFO service-api: Request completed (req:def-456, 120.5ms)
    """
    # BUG: timestamp pattern doesn't handle milliseconds
    # e.g. [2024-01-15T10:30:00.123Z] fails
    pattern = r'\[(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z)\]\s+(DEBUG|INFO|WARN|ERROR|FATAL)\s+([\w-]+):\s+(.*)'

    match = re.match(pattern, line)
    if not match:
        return None

    timestamp, level, service, rest = match.groups()

    # BUG: request ID pattern doesn't handle underscores or longer IDs
    req_match = re.search(r'\(req:([a-z]+-\d+)', rest)
    request_id = req_match.group(1) if req_match else None

    # BUG: duration pattern doesn't handle integer durations (no decimal)
    dur_match = re.search(r'(\d+\.\d+)ms', rest)
    duration_ms = float(dur_match.group(1)) if dur_match else None

    # Extract message (everything before the parenthetical)
    message = re.sub(r'\s*\(req:.*\)\s*$', '', rest).strip()

    return LogEntry(
        timestamp=timestamp,
        level=level,
        service=service,
        message=message,
        request_id=request_id,
        duration_ms=duration_ms,
    )


def parse_log_file(content: str) -> list[LogEntry]:
    """Parse multiple log lines."""
    entries = []
    for line in content.strip().splitlines():
        entry = parse_log_line(line.strip())
        if entry:
            entries.append(entry)
    return entries


def filter_by_level(entries: list[LogEntry], level: str) -> list[LogEntry]:
    return [e for e in entries if e.level == level]


def filter_by_service(entries: list[LogEntry], service: str) -> list[LogEntry]:
    return [e for e in entries if e.service == service]


def slow_requests(entries: list[LogEntry], threshold_ms: float = 100.0) -> list[LogEntry]:
    return [e for e in entries if e.duration_ms is not None and e.duration_ms > threshold_ms]
