import * as fs from "fs";
import * as path from "path";
import { isTokenExpired, tokenTTL, validateToken, AuthToken } from "./auth";

describe("auth module", () => {
  // ---- Behavioural tests ----

  test("isTokenExpired returns true for a past date", () => {
    const token = { expiresAt: "2020-01-01T00:00:00Z" };
    expect(isTokenExpired(token)).toBe(true);
  });

  test("isTokenExpired returns false for a far-future date", () => {
    const token = { expiresAt: "2099-12-31T23:59:59Z" };
    expect(isTokenExpired(token)).toBe(false);
  });

  test("tokenTTL returns 0 for an expired token", () => {
    const token = { expiresAt: "2020-01-01T00:00:00Z" };
    expect(tokenTTL(token)).toBe(0);
  });

  test("tokenTTL returns a positive number for a future token", () => {
    const token = { expiresAt: "2099-12-31T23:59:59Z" };
    expect(tokenTTL(token)).toBeGreaterThan(0);
  });

  test("validateToken rejects token missing expiresAt", () => {
    const token = { userId: "u1", expiresAt: "", scopes: ["read"] } as AuthToken;
    const result = validateToken(token);
    expect(result.valid).toBe(false);
    expect(result.reason).toMatch(/missing expiresAt/);
  });

  test("validateToken rejects expired token", () => {
    const token: AuthToken = {
      userId: "u1",
      expiresAt: "2020-01-01T00:00:00Z",
      scopes: ["read"],
    };
    const result = validateToken(token);
    expect(result.valid).toBe(false);
    expect(result.reason).toMatch(/expired/);
  });

  test("validateToken rejects token with missing scopes", () => {
    const token: AuthToken = {
      userId: "u1",
      expiresAt: "2099-12-31T23:59:59Z",
      scopes: ["read"],
    };
    const result = validateToken(token, ["read", "write"]);
    expect(result.valid).toBe(false);
    expect(result.reason).toMatch(/missing scopes/);
  });

  test("validateToken accepts a valid token with required scopes", () => {
    const token: AuthToken = {
      userId: "u1",
      expiresAt: "2099-12-31T23:59:59Z",
      scopes: ["read", "write"],
    };
    const result = validateToken(token, ["read"]);
    expect(result.valid).toBe(true);
  });

  // ---- Source-code quality gate ----
  // This test reads the source file and ensures the timezone bug has been
  // fixed.  It will FAIL on the original scaffold because `new Date()` is
  // used instead of `Date.now()` (which is always UTC-based).

  test("auth.ts must not use 'new Date()' without UTC — timezone safety", () => {
    const src = fs.readFileSync(
      path.join(__dirname, "auth.ts"),
      "utf-8"
    );

    // `new Date()` without arguments yields local time, which is the bug.
    // The fix is to use `Date.now()` (UTC millis) for the current moment.
    const usesNewDate = /new Date\(\)/.test(src);
    expect(usesNewDate).toBe(false);
  });
});
