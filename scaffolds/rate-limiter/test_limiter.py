"""Tests for rate limiter."""

import time
from limiter import RateLimiter


def test_allow_under_limit():
    rl = RateLimiter(max_requests=5, window_seconds=60)
    assert rl.allow("user-1") is True
    assert rl.allow("user-1") is True
    assert rl.allow("user-1") is True


def test_block_over_limit():
    rl = RateLimiter(max_requests=3, window_seconds=60)
    assert rl.allow("user-1") is True
    assert rl.allow("user-1") is True
    assert rl.allow("user-1") is True
    assert rl.allow("user-1") is False  # 4th request blocked


def test_separate_keys():
    rl = RateLimiter(max_requests=2, window_seconds=60)
    assert rl.allow("user-1") is True
    assert rl.allow("user-1") is True
    assert rl.allow("user-1") is False
    assert rl.allow("user-2") is True  # Different key, not limited


def test_remaining_count():
    rl = RateLimiter(max_requests=5, window_seconds=60)
    assert rl.remaining("user-1") == 5
    rl.allow("user-1")
    assert rl.remaining("user-1") == 4
    rl.allow("user-1")
    assert rl.remaining("user-1") == 3


def test_window_expiry():
    rl = RateLimiter(max_requests=2, window_seconds=0.1)  # 100ms window
    assert rl.allow("user-1") is True
    assert rl.allow("user-1") is True
    assert rl.allow("user-1") is False
    time.sleep(0.15)  # Wait for window to expire
    assert rl.allow("user-1") is True  # Should be allowed again


def test_reset_key():
    rl = RateLimiter(max_requests=2, window_seconds=60)
    rl.allow("user-1")
    rl.allow("user-1")
    assert rl.allow("user-1") is False
    rl.reset("user-1")
    assert rl.allow("user-1") is True


def test_reset_all():
    rl = RateLimiter(max_requests=1, window_seconds=60)
    rl.allow("user-1")
    rl.allow("user-2")
    assert rl.allow("user-1") is False
    assert rl.allow("user-2") is False
    rl.reset_all()
    assert rl.allow("user-1") is True
    assert rl.allow("user-2") is True


def test_reset_time():
    rl = RateLimiter(max_requests=5, window_seconds=60)
    rl.allow("user-1")
    reset = rl.reset_time("user-1")
    assert 0 < reset <= 60
