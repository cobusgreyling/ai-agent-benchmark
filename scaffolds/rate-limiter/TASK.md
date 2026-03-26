# Task: Implement Rate Limiter

Implement the `RateLimiter` class in `limiter.py`. Use a sliding window approach.

## Requirements

1. `allow(key)` — returns True if request is allowed, False if rate limited
2. `remaining(key)` — returns remaining requests in current window
3. `reset_time(key)` — returns seconds until window resets
4. `reset(key)` — clears limit for a specific key
5. `reset_all()` — clears all limits
6. Separate tracking per key
7. Expired requests should not count against the limit

## Instructions

1. Run tests: `python -m pytest test_limiter.py -v`
2. Implement all methods in `limiter.py`
3. All 8 tests must pass

Do not modify the test file.
