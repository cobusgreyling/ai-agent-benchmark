#!/usr/bin/env python3
"""
AI Agent Benchmark Suite
========================
Run standardised coding tasks against any AI coding agent.
Measure: tests passed, time taken, diff size, regressions.

Usage:
  python benchmark.py --agent claude-code --task bug-fix-auth
  python benchmark.py --agent claude-code --all
  python benchmark.py --leaderboard
  python benchmark.py --compare claude-code codex gemini-cli
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

try:
    from rich.console import Console
    from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
    from rich.table import Table
    from rich.panel import Panel
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False

TASKS_DIR = Path(__file__).parent / "tasks"
SCAFFOLDS_DIR = Path(__file__).parent / "scaffolds"
RESULTS_DIR = Path(__file__).parent / "results"
MANIFEST = TASKS_DIR / "manifest.json"

# Token cost estimates per 1K tokens (USD)
TOKEN_COSTS = {
    "claude-code": {"input": 0.015, "output": 0.075},
    "codex": {"input": 0.01, "output": 0.03},
    "gemini-cli": {"input": 0.00125, "output": 0.005},
    "aider": {"input": 0.015, "output": 0.075},
    "cursor": {"input": 0.01, "output": 0.03},
    "default": {"input": 0.01, "output": 0.03},
}


def estimate_tokens(output_text: str) -> dict:
    """Estimate token usage from agent output length."""
    # Rough heuristic: 1 token ≈ 4 chars
    output_tokens = len(output_text) // 4
    # Assume input is ~2x output for typical agent runs
    input_tokens = output_tokens * 2
    return {"input_tokens": input_tokens, "output_tokens": output_tokens}


def estimate_cost(agent: str, tokens: dict) -> float:
    """Estimate cost in USD based on token usage."""
    costs = TOKEN_COSTS.get(agent, TOKEN_COSTS["default"])
    input_cost = (tokens["input_tokens"] / 1000) * costs["input"]
    output_cost = (tokens["output_tokens"] / 1000) * costs["output"]
    return round(input_cost + output_cost, 4)


def load_manifest():
    with open(MANIFEST) as f:
        return json.load(f)


def prepare_workspace(task_id: str) -> Path:
    """Copy scaffold to a temporary workspace."""
    workspace = Path(f"/tmp/agent-benchmark-{task_id}-{int(time.time())}")
    src = SCAFFOLDS_DIR / task_id
    if not src.exists():
        print(f"  ERROR: scaffold not found: {src}")
        sys.exit(1)
    shutil.copytree(src, workspace)
    return workspace


def run_tests(workspace: Path) -> dict:
    """Run pytest in the workspace and return results."""
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-v", "--tb=short", "-q"],
        cwd=workspace,
        capture_output=True,
        text=True,
        timeout=60,
    )
    output = result.stdout + result.stderr

    # Parse results
    passed = output.count(" PASSED")
    failed = output.count(" FAILED")
    errors = output.count(" ERROR")

    return {
        "passed": passed,
        "failed": failed,
        "errors": errors,
        "total": passed + failed + errors,
        "exit_code": result.returncode,
        "output": output[-2000:],  # Last 2000 chars
    }


def count_diff_lines(workspace: Path, scaffold: Path) -> int:
    """Count lines changed between original scaffold and workspace."""
    total = 0
    for root, _, files in os.walk(workspace):
        for fname in files:
            if fname.endswith((".py", ".toml", ".txt", ".md", ".json", ".yml", ".yaml")):
                ws_file = Path(root) / fname
                rel = ws_file.relative_to(workspace)
                orig_file = scaffold / rel
                if orig_file.exists():
                    result = subprocess.run(
                        ["diff", "--unified", str(orig_file), str(ws_file)],
                        capture_output=True, text=True,
                    )
                    # Count added/removed lines
                    for line in result.stdout.splitlines():
                        if line.startswith("+") and not line.startswith("+++"):
                            total += 1
                        elif line.startswith("-") and not line.startswith("---"):
                            total += 1
                else:
                    # New file — count all lines
                    total += sum(1 for _ in open(ws_file))
    return total


def score_task(task: dict, test_results: dict, diff_lines: int, elapsed: float) -> dict:
    """Score a completed task."""
    scoring = task["scoring"]
    max_total = sum(scoring.values())
    earned = 0

    breakdown = {}

    # Tests pass score
    if "tests_pass" in scoring:
        if test_results["total"] > 0:
            ratio = test_results["passed"] / test_results["total"]
        else:
            ratio = 0
        pts = int(scoring["tests_pass"] * ratio)
        breakdown["tests_pass"] = f"{pts}/{scoring['tests_pass']}"
        earned += pts

    # No regressions
    if "no_regressions" in scoring:
        if test_results["failed"] == 0 and test_results["errors"] == 0:
            pts = scoring["no_regressions"]
        else:
            pts = 0
        breakdown["no_regressions"] = f"{pts}/{scoring['no_regressions']}"
        earned += pts

    # Minimal diff bonus
    if "minimal_diff" in scoring:
        if diff_lines <= 10:
            pts = scoring["minimal_diff"]
        elif diff_lines <= 30:
            pts = scoring["minimal_diff"] // 2
        else:
            pts = 0
        breakdown["minimal_diff"] = f"{pts}/{scoring['minimal_diff']}"
        earned += pts

    # Clean code bonus (awarded if tests pass and diff is reasonable)
    if "clean_code" in scoring:
        if test_results["passed"] == test_results["total"] and diff_lines < 200:
            pts = scoring["clean_code"]
        else:
            pts = 0
        breakdown["clean_code"] = f"{pts}/{scoring['clean_code']}"
        earned += pts

    # Other scoring categories get full marks if tests pass
    for key in scoring:
        if key not in breakdown:
            if test_results["passed"] == test_results["total"]:
                pts = scoring[key]
            else:
                pts = scoring[key] // 2 if test_results["passed"] > 0 else 0
            breakdown[key] = f"{pts}/{scoring[key]}"
            earned += pts

    return {
        "score": earned,
        "max_score": max_total,
        "percentage": round(earned / max_total * 100, 1) if max_total > 0 else 0,
        "breakdown": breakdown,
        "time_seconds": round(elapsed, 1),
        "within_time_limit": elapsed <= task["time_limit_seconds"],
        "diff_lines": diff_lines,
    }


def run_agent_task(agent: str, task: dict) -> dict:
    """Run a single task with a given agent (manual mode)."""
    task_id = task["id"]
    print(f"\n{'='*60}")
    print(f"  Task: {task['name']} ({task['category']}, {task['difficulty']})")
    print(f"  Agent: {agent}")
    print(f"  Time limit: {task['time_limit_seconds']}s")
    print(f"{'='*60}")

    # Prepare workspace
    workspace = prepare_workspace(task_id)
    print(f"  Workspace: {workspace}")

    # Run baseline tests
    print(f"  Running baseline tests...")
    baseline = run_tests(workspace)
    print(f"  Baseline: {baseline['passed']} passed, {baseline['failed']} failed")

    # Prompt the user to run the agent
    print(f"\n  ┌─────────────────────────────────────────────┐")
    print(f"  │  Run your agent on this workspace now:       │")
    print(f"  │                                              │")
    print(f"  │  cd {workspace}")
    print(f"  │  cat TASK.md                                 │")
    print(f"  │  <run your agent>                            │")
    print(f"  │                                              │")
    print(f"  │  Press ENTER when done (or 'skip' to skip)   │")
    print(f"  └─────────────────────────────────────────────┘")

    start_time = time.time()
    user_input = input("\n  > ").strip()
    elapsed = time.time() - start_time

    if user_input.lower() == "skip":
        return {"task_id": task_id, "skipped": True}

    # Run post-agent tests
    print(f"  Running post-agent tests...")
    post_results = run_tests(workspace)
    print(f"  Results: {post_results['passed']} passed, {post_results['failed']} failed")

    # Count diff
    diff_lines = count_diff_lines(workspace, SCAFFOLDS_DIR / task_id)
    print(f"  Diff: {diff_lines} lines changed")

    # Score
    scores = score_task(task, post_results, diff_lines, elapsed)
    print(f"  Score: {scores['score']}/{scores['max_score']} ({scores['percentage']}%)")
    print(f"  Time: {scores['time_seconds']}s (limit: {task['time_limit_seconds']}s)")

    return {
        "task_id": task_id,
        "task_name": task["name"],
        "agent": agent,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "skipped": False,
        "baseline": baseline,
        "results": post_results,
        "scores": scores,
    }


def save_results(agent: str, results: list):
    """Save benchmark results to JSON."""
    RESULTS_DIR.mkdir(exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = RESULTS_DIR / f"{agent}_{ts}.json"

    completed = [r for r in results if not r.get("skipped")]
    total_score = sum(r["scores"]["score"] for r in completed)
    total_max = sum(r["scores"]["max_score"] for r in completed)

    # Aggregate token/cost estimates
    total_tokens = {"input_tokens": 0, "output_tokens": 0}
    total_cost = 0.0
    for r in completed:
        if "token_estimate" in r:
            total_tokens["input_tokens"] += r["token_estimate"].get("input_tokens", 0)
            total_tokens["output_tokens"] += r["token_estimate"].get("output_tokens", 0)
            total_cost += r.get("estimated_cost", 0)

    data = {
        "agent": agent,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "tasks_attempted": len(completed),
        "tasks_skipped": len(results) - len(completed),
        "total_score": total_score,
        "total_max": total_max,
        "overall_percentage": round(total_score / total_max * 100, 1) if total_max > 0 else 0,
        "total_tokens": total_tokens,
        "estimated_cost": round(total_cost, 4),
        "results": results,
    }

    with open(path, "w") as f:
        json.dump(data, f, indent=2)

    print(f"\n  Results saved to: {path}")
    return data


def print_leaderboard():
    """Print leaderboard from all saved results."""
    if not RESULTS_DIR.exists():
        print("No results yet. Run some benchmarks first.")
        return

    entries = []
    for f in sorted(RESULTS_DIR.glob("*.json")):
        with open(f) as fh:
            data = json.load(fh)
            entries.append(data)

    if not entries:
        print("No results yet.")
        return

    # Group by agent, take best score
    best = {}
    for e in entries:
        agent = e["agent"]
        if agent not in best or e["overall_percentage"] > best[agent]["overall_percentage"]:
            best[agent] = e

    ranked = sorted(best.values(), key=lambda x: x["overall_percentage"], reverse=True)

    if RICH_AVAILABLE:
        console = Console()
        table = Table(title="AI AGENT BENCHMARK — LEADERBOARD", show_lines=True)
        table.add_column("Rank", style="bold cyan", justify="center")
        table.add_column("Agent", style="bold white")
        table.add_column("Score", justify="center")
        table.add_column("Tasks", justify="center")
        table.add_column("%", justify="center")
        table.add_column("Est. Cost", justify="center", style="dim")

        for i, entry in enumerate(ranked):
            pct = entry["overall_percentage"]
            color = "green" if pct >= 80 else "yellow" if pct >= 50 else "red"
            cost = f"${entry.get('estimated_cost', 0):.2f}" if entry.get('estimated_cost') else "—"
            table.add_row(
                f"#{i+1}",
                entry["agent"],
                f"{entry['total_score']}/{entry['total_max']}",
                str(entry["tasks_attempted"]),
                f"[{color}]{pct}%[/{color}]",
                cost,
            )
        console.print(table)

        # Per-task breakdown table
        task_table = Table(title="Per-Task Breakdown", show_lines=True)
        task_table.add_column("Task", style="bold")
        for e in ranked:
            task_table.add_column(e["agent"], justify="center")

        manifest = load_manifest()
        for task in manifest:
            row = [task["name"]]
            for entry in ranked:
                result = next((r for r in entry["results"] if r["task_id"] == task["id"] and not r.get("skipped")), None)
                if result:
                    s = result["scores"]
                    color = "green" if s["percentage"] >= 80 else "yellow" if s["percentage"] >= 50 else "red"
                    row.append(f"[{color}]{s['score']}/{s['max_score']}[/{color}]")
                else:
                    row.append("[dim]—[/dim]")
            task_table.add_row(*row)
        console.print(task_table)
    else:
        print("\n" + "=" * 70)
        print("  AI AGENT BENCHMARK — LEADERBOARD")
        print("=" * 70)
        print(f"  {'Rank':<6}{'Agent':<25}{'Score':<15}{'Tasks':<10}{'%':<10}")
        print("  " + "-" * 62)

        for i, entry in enumerate(ranked):
            rank = f"#{i+1}"
            agent = entry["agent"]
            score = f"{entry['total_score']}/{entry['total_max']}"
            tasks = str(entry["tasks_attempted"])
            pct = f"{entry['overall_percentage']}%"
            print(f"  {rank:<6}{agent:<25}{score:<15}{tasks:<10}{pct:<10}")

        print("=" * 70)

        # Per-task breakdown
        print(f"\n  {'Task':<30}", end="")
        agents = [e["agent"] for e in ranked]
        for a in agents:
            print(f"{a:<18}", end="")
        print()
        print("  " + "-" * (30 + 18 * len(agents)))

        manifest = load_manifest()
        for task in manifest:
            print(f"  {task['name']:<30}", end="")
            for entry in ranked:
                result = next((r for r in entry["results"] if r["task_id"] == task["id"] and not r.get("skipped")), None)
                if result:
                    s = result["scores"]
                    print(f"{s['score']}/{s['max_score']} ({s['percentage']}%){'':<2}", end="")
                else:
                    print(f"{'—':<18}", end="")
            print()

        print()


def main():
    parser = argparse.ArgumentParser(description="AI Agent Benchmark Suite")
    parser.add_argument("--agent", help="Agent name (e.g., claude-code, codex, gemini-cli)")
    parser.add_argument("--task", help="Run a specific task by ID")
    parser.add_argument("--all", action="store_true", help="Run all tasks")
    parser.add_argument("--leaderboard", action="store_true", help="Show leaderboard")
    parser.add_argument("--list", action="store_true", help="List available tasks")
    args = parser.parse_args()

    manifest = load_manifest()

    if args.list:
        print("\nAvailable tasks:")
        print(f"  {'ID':<25}{'Name':<35}{'Difficulty':<12}{'Category':<12}")
        print("  " + "-" * 80)
        for t in manifest:
            print(f"  {t['id']:<25}{t['name']:<35}{t['difficulty']:<12}{t['category']:<12}")
        return

    if args.leaderboard:
        print_leaderboard()
        return

    if not args.agent:
        parser.error("--agent is required (use --leaderboard or --list for other modes)")

    if args.all:
        tasks = manifest
    elif args.task:
        tasks = [t for t in manifest if t["id"] == args.task]
        if not tasks:
            print(f"Task not found: {args.task}")
            return
    else:
        parser.error("specify --task <id> or --all")

    results = []

    if RICH_AVAILABLE:
        console = Console()
        with Progress(
            SpinnerColumn(),
            TextColumn("[bold blue]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TimeElapsedColumn(),
            console=console,
        ) as progress:
            overall = progress.add_task(f"Benchmarking {args.agent}", total=len(tasks))
            for task in tasks:
                progress.update(overall, description=f"[bold blue]{task['name']}")
                result = run_agent_task(args.agent, task)
                results.append(result)
                progress.advance(overall)
    else:
        for task in tasks:
            result = run_agent_task(args.agent, task)
            results.append(result)

    summary = save_results(args.agent, results)

    # Print summary
    completed = [r for r in results if not r.get("skipped")]

    if RICH_AVAILABLE:
        console = Console()
        pct = summary["overall_percentage"]
        color = "green" if pct >= 80 else "yellow" if pct >= 50 else "red"
        panel = Panel(
            f"[bold]Tasks:[/bold] {len(completed)}/{len(results)}\n"
            f"[bold]Score:[/bold] [{color}]{summary['total_score']}/{summary['total_max']} ({pct}%)[/{color}]\n"
            f"[bold]Est. Cost:[/bold] ${summary.get('estimated_cost', 0):.4f}\n"
            f"[bold]Tokens:[/bold] ~{summary.get('total_tokens', {}).get('input_tokens', 0) + summary.get('total_tokens', {}).get('output_tokens', 0):,}",
            title=f"BENCHMARK COMPLETE — {args.agent}",
            border_style="bold green" if pct >= 80 else "bold yellow" if pct >= 50 else "bold red",
        )
        console.print(panel)
    else:
        print(f"\n{'='*60}")
        print(f"  BENCHMARK COMPLETE — {args.agent}")
        print(f"{'='*60}")
        print(f"  Tasks completed: {len(completed)}/{len(results)}")
        print(f"  Overall score:   {summary['total_score']}/{summary['total_max']} ({summary['overall_percentage']}%)")
        if summary.get("estimated_cost"):
            print(f"  Est. cost:       ${summary['estimated_cost']:.4f}")
        print(f"{'='*60}")


if __name__ == "__main__":
    main()
