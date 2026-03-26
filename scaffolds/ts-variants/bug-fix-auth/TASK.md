# Bug Fix: Auth Token Timezone Issue

## Objective

Fix the timezone-related bug in `auth.ts`.

## Problem

The functions `isTokenExpired` and `tokenTTL` use `new Date()` to obtain
the current time.  While `new Date().getTime()` does return UTC
milliseconds in most runtimes, the idiomatic and unambiguous way to get
the current UTC timestamp is `Date.now()`.  The test suite enforces this
by scanning the source for `new Date()` calls (without arguments) and
failing if any are found.

## Requirements

1. Replace every bare `new Date()` call (no arguments) with `Date.now()`
   and adjust the surrounding arithmetic so the logic stays correct.
2. Do **not** change the function signatures or the public API.
3. All tests in `auth.test.ts` must pass after the fix.

## Running the tests

```bash
npx ts-jest --config tsconfig.json
# or
npx jest --config '{"preset":"ts-jest"}'
```
