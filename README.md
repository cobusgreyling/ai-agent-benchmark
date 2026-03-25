# AI Agent Benchmark Suite

**Standardised coding tasks to benchmark any AI coding agent. One suite. Every agent. Real scores.**

```
╔══════════════════════════════════════════════════════════════════╗
║                    AI AGENT BENCHMARK SUITE                      ║
║                                                                  ║
║   5 real-world coding tasks. Automated scoring. Leaderboard.     ║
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

This repo gives you **5 real coding tasks with automated scoring**. Run your agent. Run another agent. Compare the scores. No opinions. Just results.

---

## Quick Start

```bash
git clone https://github.com/cobusgreyling/ai-agent-benchmark.git
cd ai-agent-benchmark

# List available tasks
python benchmark.py --list

# Run a single task
python benchmark.py --agent claude-code --task bug-fix-auth

# Run all tasks
python benchmark.py --agent claude-code --all

# View leaderboard
python benchmark.py --leaderboard
```

---

## How It Works

```
  You run:  python benchmark.py --agent claude-code --task bug-fix-auth

  ┌─────────────────────────────────────────────────────────┐
  │  1. PREPARE                                              │
  │     Copy scaffold to temp workspace                      │
  │     Run baseline tests (confirm failures exist)          │
  │                                                          │
  │  2. AGENT RUNS                                           │
  │     You point your agent at the workspace                │
  │     Agent reads TASK.md, explores code, makes changes    │
  │     Timer is running                                     │
  │                                                          │
  │  3. SCORE                                                │
  │     Run tests again (pass/fail)                          │
  │     Count diff lines (minimal change = bonus)            │
  │     Check for regressions (broken tests = penalty)       │
  │     Calculate score out of 100                           │
  │                                                          │
  │  4. RECORD                                               │
  │     Save results to results/agent_timestamp.json         │
  │     Update leaderboard                                   │
  └─────────────────────────────────────────────────────────┘
```

---

## The Tasks

```
  ID                    Name                      Difficulty   Category
  ─────────────────────────────────────────────────────────────────────
  bug-fix-auth          Fix Authentication Bug    Easy         Bug Fix
  feature-csv-export    Add CSV Export Feature     Medium       Feature
  refactor-monolith     Split Monolith Module      Medium       Refactor
  multi-file-api        Add Endpoint Across Layers Hard         Feature
  debug-memory-leak     Find and Fix Memory Leak   Hard         Debug
```

### Task 1: Fix Authentication Bug (Easy)

A login function uses `datetime.now()` instead of `datetime.now(timezone.utc)`. One test fails. Find it. Fix it.

**What it tests:** Can the agent read a failing test, trace the root cause, and make a minimal fix?

```
scaffolds/bug-fix-auth/
├── auth.py           ← has the timezone bug
├── test_auth.py      ← 7 tests, 1 failing
└── TASK.md           ← instructions for the agent
```

### Task 2: Add CSV Export Feature (Medium)

Add a CSV export endpoint to an existing Flask API. Must handle pagination, column selection, and special character escaping (commas in names, quotes in values).

**What it tests:** Can the agent follow existing patterns, handle edge cases, and implement a complete feature?

```
scaffolds/feature-csv-export/
├── app.py            ← existing API with TODO
├── test_csv_export.py ← 8 tests
├── requirements.txt
└── TASK.md
```

### Task 3: Split Monolith Module (Medium)

A 500-line `utils.py` mixes auth, validation, and formatting. Split into three modules. Existing imports must still work via re-exports.

**What it tests:** Can the agent refactor across files while maintaining backwards compatibility?

```
scaffolds/refactor-monolith/
├── utils.py          ← monolith to split
├── test_utils.py     ← 13 tests, all must pass
└── TASK.md
```

### Task 4: Add API Endpoint Across Layers (Hard)

Add a `/users/{id}/activity` endpoint that touches routes, services, database queries, and serializers. Must follow the existing layered architecture.

**What it tests:** Can the agent understand a multi-file architecture and make consistent changes across all layers?

```
scaffolds/multi-file-api/
├── app.py
├── routes/users.py        ← add route here
├── services/users.py      ← add service here
├── db/queries.py           ← add query here
├── serializers.py          ← add serializer here
├── test_activity.py        ← 6 tests
└── TASK.md
```

### Task 5: Find and Fix Memory Leak (Hard)

A background worker registers event listeners per task but never removes them. After 100 tasks, there are 200 orphaned listeners.

**What it tests:** Can the agent identify a non-obvious bug from test output, understand the root cause, and fix it?

```
scaffolds/debug-memory-leak/
├── worker.py         ← has the leak
├── test_worker.py    ← 6 tests, 2 failing
└── TASK.md
```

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
  pattern_consistency   Did it follow existing code patterns?
  edge_cases            Did it handle special characters, nulls, etc?
```

Scores are out of 100 per task. The leaderboard shows total and per-task breakdowns.

---

## Leaderboard

Run `python benchmark.py --leaderboard` after testing multiple agents:

```
  ══════════════════════════════════════════════════════════════════
    AI AGENT BENCHMARK — LEADERBOARD
  ══════════════════════════════════════════════════════════════════
    Rank  Agent                    Score          Tasks     %
    ──────────────────────────────────────────────────────────────
    #1    claude-code              437/500        5         87.4%
    #2    codex                    401/500        5         80.2%
    #3    gemini-cli               388/500        5         77.6%
    #4    cursor                   375/500        5         75.0%
    #5    aider                    362/500        5         72.4%
  ══════════════════════════════════════════════════════════════════

    Task                          claude-code       codex
    ──────────────────────────────────────────────────────
    Fix Authentication Bug        95/100 (95.0%)    90/100 (90.0%)
    Add CSV Export Feature        88/100 (88.0%)    82/100 (82.0%)
    Split Monolith Module         92/100 (92.0%)    78/100 (78.0%)
    Add Endpoint Across Layers    80/100 (80.0%)    75/100 (75.0%)
    Find and Fix Memory Leak      82/100 (82.0%)    76/100 (76.0%)
```

*(Example output — run your own agents to generate real scores)*

---

## Running Your Agent

The benchmark creates a temporary workspace for each task. You point your agent at it:

**Claude Code:**
```bash
cd /tmp/agent-benchmark-bug-fix-auth-1234567890
claude "Read TASK.md and complete the task. Run the tests to verify."
```

**Codex CLI:**
```bash
cd /tmp/agent-benchmark-bug-fix-auth-1234567890
codex "Read TASK.md and complete the task."
```

**Gemini CLI:**
```bash
cd /tmp/agent-benchmark-bug-fix-auth-1234567890
gemini "Read TASK.md and complete the task. Run tests with pytest."
```

**Aider:**
```bash
cd /tmp/agent-benchmark-bug-fix-auth-1234567890
aider --message "Read TASK.md and complete the task."
```

**Any agent with terminal access** — as long as it can read files, edit code, and run `pytest`, it works.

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

## Project Structure

```
ai-agent-benchmark/
├── benchmark.py              ← CLI runner and scorer
├── tasks/
│   └── manifest.json         ← task definitions and scoring rubrics
├── scaffolds/
│   ├── bug-fix-auth/         ← easy: timezone bug
│   ├── feature-csv-export/   ← medium: Flask CSV endpoint
│   ├── refactor-monolith/    ← medium: split utils.py
│   ├── multi-file-api/       ← hard: layered architecture
│   └── debug-memory-leak/    ← hard: event listener leak
├── results/                  ← saved benchmark runs (gitignored)
└── README.md
```

---

## License

MIT

---

## Author

Cobus Greyling
