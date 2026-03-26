# Community Leaderboard

**Submit your scores. See how your agent stacks up.**

---

## Current Rankings

| Rank | Agent | Score | Tasks | % | Blind | Date |
|------|-------|-------|-------|---|-------|------|
| — | *Be the first to submit* | — | — | — | — | — |

---

## How to Submit

1. Run the full benchmark:

```bash
python autorun.py --agent <your-agent> --all
```

2. Optionally run blind mode (harder — no hints):

```bash
python autorun.py --agent <your-agent> --all --blind
```

3. Open a PR with:
   - Your result JSON from `results/`
   - Your agent name and version
   - Whether you used blind mode

4. We'll verify and add your score.

---

## Rules

- **All 15 tasks required** for leaderboard ranking
- **No manual intervention** — the agent must solve tasks autonomously
- **No test modifications** — test files are read-only
- **Time limits enforced** — each task has a time cap
- **Reproducible** — include the result JSON so others can verify
- Blind mode scores are tracked separately and marked with a flag

---

## Scoring

Each task is scored out of 100 points with weighted rubrics:

```
  tests_pass          Did tests pass?              40-60 pts
  no_regressions      Nothing broken?              15-20 pts
  task_specific       Category-specific criteria   10-25 pts
  clean_code          Clean and minimal changes?   10 pts
```

Overall percentage = total earned / total possible across all 15 tasks.

---

## Blind Mode

Blind mode strips all hints, TODO comments, and detailed instructions from TASK.md.
The agent gets only: the failing tests and a one-line instruction to fix them.

This tests raw reasoning ability — can the agent figure out what's wrong from test output alone?

Blind scores are shown separately in the leaderboard.

---

## Verify a Submission

```bash
# Re-run a specific agent's result
python autorun.py --agent <agent-name> --all

# Compare results
python report.py results/ --compare -o comparison.html
```
