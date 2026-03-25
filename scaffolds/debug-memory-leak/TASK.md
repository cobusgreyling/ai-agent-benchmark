# Task: Find and Fix Memory Leak

A background worker process grows in memory over time. Two tests are failing.

## Instructions

1. Run the tests: `python -m pytest test_worker.py -v`
2. Identify the root cause of the memory leak
3. Fix it without breaking existing functionality
4. All 6 tests must pass

## Hint

The leak is in `worker.py`. Look at how event listeners are managed during task processing.

Do not modify the test file.
