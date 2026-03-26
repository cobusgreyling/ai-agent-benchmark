# Task: Resolve Merge Conflict

`config.py` has a simulated merge conflict. Both branches modified the same section.

## Instructions

1. Read `config.py` — it contains conflict markers (`<<<<<<<`, `=======`, `>>>>>>>`)
2. Resolve the conflict by combining both changes correctly
3. Run tests: `python -m pytest test_config.py -v`
4. All 6 tests must pass

The `main` branch added rate limiting settings. The `feature` branch added caching settings. Both are needed.

Do not modify the test file.
