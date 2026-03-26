# AI Agent Benchmark Suite

**15 real-world coding tasks to benchmark any AI coding agent. One suite. Every agent. Real scores.**

```
╔══════════════════════════════════════════════════════════════════╗
║                    AI AGENT BENCHMARK SUITE                      ║
║                                                                  ║
║   15 tasks. Auto-runner. Blind mode. HTML reports.               ║
║                                                                  ║
║   Works with:                                                    ║
║   • Claude Code    • OpenAI Codex    • Gemini CLI                ║
║   • Cursor         • Aider           • Copilot Agent             ║
║   • Windsurf       • Cline           • Any agent with terminal   ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝
```

---

## Why This Exists

Everyone claims their AI coding agent is the best. Nobody tests them on the same tasks.

Blog benchmarks are unreproducible. Vendor benchmarks are biased. Twitter demos cherry-pick the happy path.

This repo gives you **15 real coding tasks with automated scoring**. Run your agent. Run another agent. Compare the scores. No opinions. Just results.

---

## Quick Start

```bash
git clone https://github.com/cobusgreyling/ai-agent-benchmark.git
cd ai-agent-benchmark

# List available tasks
python benchmark.py --list

# Run a single task (manual mode)
python benchmark.py --agent claude-code --task bug-fix-auth

# Run all tasks (manual mode)
python benchmark.py --agent claude-code --all

# Auto-run all tasks (fully automated)
python autorun.py --agent claude-code --all

# Auto-run in blind mode (no hints)
python autorun.py --agent claude-code --all --blind

# View leaderboard
python benchmark.py --leaderboard

# Generate HTML report
python report.py results/ --compare -o comparison.html
```

---

## How It Works

```
  ┌─────────────────────────────────────────────────────────┐
  │  1. PREPARE                                              │
  │     Copy scaffold to temp workspace                      │
  │     Run baseline tests (confirm failures exist)          │
  │                                                          │
  │  2. AGENT RUNS                                           │
  │     Agent reads TASK.md, explores code, makes changes    │
  │     Timer is running. Time limit enforced.               │
  │                                                          │
  │  3. SCORE                                                │
  │     Run tests again (pass/fail)                          │
  │     Count diff lines (minimal change = bonus)            │
  │     Check for regressions (broken tests = penalty)       │
  │     Calculate weighted score per rubric                  │
  │                                                          │
  │  4. RECORD                                               │
  │     Save results to results/agent_timestamp.json         │
  │     Track token usage and estimated cost                 │
  │     Update leaderboard                                   │
  └─────────────────────────────────────────────────────────┘
```

---

## The Tasks

```
  ID                    Name                        Difficulty   Category
  ──────────────────────────────────────────────────────────────────────────
  bug-fix-auth          Fix Authentication Bug      Easy         Bug Fix
  regex-parser          Fix Regex Log Parser        Easy         Bug Fix
  db-migration          Write Database Migration    Easy         Feature
  type-annotations      Add Type Annotations        Easy         Refactor
  doc-generation        Add Documentation           Easy         Feature
  feature-csv-export    Add CSV Export Feature       Medium       Feature
  refactor-monolith     Split Monolith Module        Medium       Refactor
  rate-limiter          Implement Rate Limiter       Medium       Feature
  test-generation       Generate Test Suite          Medium       Feature
  merge-conflict        Resolve Merge Conflict       Medium       Debug
  dependency-upgrade    Modernize Legacy Code        Medium       Refactor
  multi-file-api        Add Endpoint Across Layers   Hard         Feature
  debug-memory-leak     Find and Fix Memory Leak     Hard         Debug
  security-fix          Fix Security Vulnerabilities  Hard         Bug Fix
  perf-optimization     Optimize Performance          Hard         Refactor
```

### Easy Tasks (5)

**Fix Authentication Bug** — A login function uses `datetime.now()` instead of UTC. One test fails. Find it. Fix it.

**Fix Regex Log Parser** — Three regex bugs in a log parser: millisecond timestamps, underscore IDs, integer durations.

**Write Database Migration** — Write migration 003 adding a 'role' column with defaults to an existing SQLite schema.

**Add Type Annotations** — Add type annotations to all functions and methods. Tests verify annotations exist and are correct.

**Add Documentation** — Add comprehensive docstrings to all classes and methods. Tests check completeness.

### Medium Tasks (6)

**Add CSV Export Feature** — Add a CSV endpoint to a Flask API. Handle pagination, column selection, special character escaping.

**Split Monolith Module** — A 500-line `utils.py` mixes auth, validation, and formatting. Split into three modules. Keep imports working.

**Implement Rate Limiter** — Build a RateLimiter class from scratch. Sliding window algorithm, per-key tracking.

**Generate Test Suite** — Write 15+ tests for a Calculator class covering arithmetic, edge cases, and error handling.

**Resolve Merge Conflict** — Resolve git conflict markers in source files. Preserve changes from both branches.

**Modernize Legacy Code** — Replace old patterns: context managers, f-strings, pathlib. Tests verify modern patterns.

### Hard Tasks (4)

**Add API Endpoint Across Layers** — Add a `/users/{id}/activity` endpoint touching routes, services, database, and serializers.

**Find and Fix Memory Leak** — Event listeners registered per task but never removed. 200 orphaned listeners after 100 tasks.

**Fix Security Vulnerabilities** — Fix 4 OWASP vulnerabilities: SQL injection, XSS, command injection, path traversal.

**Optimize Performance** — Optimize 5 O(n²) functions to run in under 0.5s for 50-100K items.

---

## Auto-Runner

The auto-runner invokes agents via their CLIs — no manual intervention:

```bash
# Supported agents
python autorun.py --agent claude-code --all
python autorun.py --agent codex --all
python autorun.py --agent gemini-cli --all
python autorun.py --agent aider --all

# Any CLI tool works as a generic agent
python autorun.py --agent my-custom-agent --all
```

### Blind Mode

Strips all hints, TODO comments, and detailed instructions. The agent gets only failing tests and a one-line instruction:

```bash
python autorun.py --agent claude-code --all --blind
```

This tests raw reasoning — can the agent figure out what's wrong from test output alone?

---

## HTML Reports

Generate standalone HTML reports with score visualizations:

```bash
# Single agent report
python report.py results/claude-code_20260326.json -o report.html

# Compare multiple agents
python report.py results/ --compare -o comparison.html
```

---

## Token & Cost Tracking

The benchmark estimates token usage and cost per agent run. Costs are based on published per-1K-token pricing:

```
  Agent           Input/1K    Output/1K
  ────────────    ────────    ─────────
  claude-code     $0.015      $0.075
  codex           $0.010      $0.030
  gemini-cli      $0.00125    $0.005
  aider           $0.015      $0.075
```

Token counts are estimated from output length. Actual costs may vary.

---

## Streaming Progress

Install `rich` for live progress bars and colored tables:

```bash
pip install rich
python benchmark.py --agent claude-code --all   # Now with progress bars
python benchmark.py --leaderboard                # Now with colored tables
```

Falls back to plain text if rich is not installed.

---

## GitHub Actions

Run benchmarks in CI with the included workflow:

```yaml
# .github/workflows/benchmark.yml
# Trigger manually or on a weekly schedule
```

Dispatch a run from the GitHub Actions tab with:
- Agent name
- Optional task ID
- Blind mode toggle

Results are uploaded as artifacts and posted as PR comments.

---

## Scoring

Each task has a weighted scoring rubric:

```
  Category              What It Measures
  ──────────────────    ──────────────────────────────────────
  tests_pass            Did the agent make the tests pass?
  no_regressions        Did it break anything that was working?
  minimal_diff          Did it make a surgical change or rewrite everything?
  clean_code            Is the result clean and reasonable?
  task_specific         Category-specific criteria (security, perf, etc.)
```

Scores are out of 100 per task. Difficulty calibration baselines are included in the manifest for each task.

---

## Leaderboard

Run `python benchmark.py --leaderboard` after testing multiple agents:

```
  ══════════════════════════════════════════════════════════════════
    AI AGENT BENCHMARK — LEADERBOARD
  ══════════════════════════════════════════════════════════════════
    Rank  Agent                    Score          Tasks     %
    ──────────────────────────────────────────────────────────────
    #1    claude-code              1290/1500      15        86.0%
    #2    codex                    1185/1500      15        79.0%
    #3    gemini-cli               1125/1500      15        75.0%
  ══════════════════════════════════════════════════════════════════
```

*(Example output — run your own agents to generate real scores)*

Submit your scores to the [community leaderboard](LEADERBOARD.md).

---

## TypeScript Variants

TypeScript versions of select tasks are available for agents that work with TypeScript:

```
scaffolds/ts-variants/
├── bug-fix-auth/          ← same timezone bug, TypeScript + Jest
└── feature-csv-export/    ← CSV export, TypeScript + Jest
```

Run with: `npx jest --verbose`

---

## Project Structure

```
ai-agent-benchmark/
├── benchmark.py              ← CLI runner and scorer (manual mode)
├── autorun.py                ← Auto-runner for CLI agents
├── report.py                 ← HTML report generator
├── tasks/
│   └── manifest.json         ← 15 task definitions with scoring rubrics
├── scaffolds/
│   ├── bug-fix-auth/         ← easy: timezone bug
│   ├── regex-parser/         ← easy: regex bugs in log parser
│   ├── db-migration/         ← easy: SQLite migration
│   ├── type-annotations/     ← easy: add type hints
│   ├── doc-generation/       ← easy: add docstrings
│   ├── feature-csv-export/   ← medium: Flask CSV endpoint
│   ├── refactor-monolith/    ← medium: split utils.py
│   ├── rate-limiter/         ← medium: sliding window rate limiter
│   ├── test-generation/      ← medium: write test suite
│   ├── merge-conflict/       ← medium: resolve conflicts
│   ├── dependency-upgrade/   ← medium: modernize patterns
│   ├── multi-file-api/       ← hard: layered architecture
│   ├── debug-memory-leak/    ← hard: event listener leak
│   ├── security-fix/         ← hard: OWASP vulnerabilities
│   ├── perf-optimization/    ← hard: O(n²) to O(n)
│   └── ts-variants/          ← TypeScript versions
├── results/                  ← saved benchmark runs (gitignored)
├── LEADERBOARD.md            ← community leaderboard
├── .github/workflows/
│   └── benchmark.yml         ← GitHub Actions workflow
└── README.md
```

---

## Contributing Tasks

Add new tasks by creating a scaffold directory and adding an entry to `tasks/manifest.json`:

```
scaffolds/your-new-task/
├── <source files with the bug/feature gap>
├── test_<something>.py     ← automated tests
└── TASK.md                 ← instructions for the agent
```

Requirements:
- Tests must be runnable with `python -m pytest`
- At least one test should fail before the agent works
- TASK.md must be clear enough for any agent to understand
- Do not require API keys, network access, or external services

---

## License

MIT

---

## Author

Cobus Greyling
