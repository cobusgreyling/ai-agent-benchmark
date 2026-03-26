#!/usr/bin/env python3
"""
Auto-runner — invoke AI coding agents via their CLIs automatically.
No manual intervention. One command benchmarks any supported agent.

Usage:
  python autorun.py --agent claude-code --all
  python autorun.py --agent codex --task bug-fix-auth
  python autorun.py --agent gemini-cli --all --blind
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

from benchmark import (
    load_manifest, prepare_workspace, run_tests, count_diff_lines,
    score_task, save_results, SCAFFOLDS_DIR,
)

# Agent CLI commands and how to invoke them
AGENT_COMMANDS = {
    "claude-code": {
        "cmd": "claude",
        "prompt_flag": "-p",
        "template": '{cmd} {prompt_flag} "Read TASK.md and complete the task. Run the tests with pytest to verify. Do not modify any test files."',
    },
    "codex": {
        "cmd": "codex",
        "prompt_flag": "",
        "template": '{cmd} "Read TASK.md and complete the task. Run the tests with pytest to verify. Do not modify any test files."',
    },
    "gemini-cli": {
        "cmd": "gemini",
        "prompt_flag": "",
        "template": '{cmd} "Read TASK.md and complete the task. Run the tests with pytest to verify. Do not modify any test files."',
    },
    "aider": {
        "cmd": "aider",
        "prompt_flag": "--message",
        "template": '{cmd} {prompt_flag} "Read TASK.md and complete the task. Run tests with pytest." --yes',
    },
    "cursor": {
        "cmd": "cursor",
        "prompt_flag": "",
        "template": '{cmd} "Read TASK.md and complete the task. Run the tests."',
    },
    "cline": {
        "cmd": "cline",
        "prompt_flag": "",
        "template": '{cmd} "Read TASK.md and complete the task."',
    },
}


def strip_hints(workspace: Path):
    """Blind mode: remove comments, hints, and simplify TASK.md."""
    task_md = workspace / "TASK.md"
    if task_md.exists():
        content = task_md.read_text()
        # Replace detailed hints with minimal instructions
        lines = content.splitlines()
        minimal = [lines[0]]  # Keep title
        minimal.append("")
        minimal.append("Fix the failing tests. Run: `python -m pytest -v`")
        minimal.append("")
        minimal.append("Do not modify test files.")
        task_md.write_text("\n".join(minimal))

    # Strip TODO comments from source files
    for py_file in workspace.glob("*.py"):
        if py_file.name.startswith("test_"):
            continue
        content = py_file.read_text()
        lines = content.splitlines()
        cleaned = [line for line in lines if not line.strip().startswith("# TODO") and not line.strip().startswith("# BUG")]
        py_file.write_text("\n".join(cleaned))


def run_agent(agent_name: str, workspace: Path, time_limit: int) -> dict:
    """Run an agent CLI in the workspace and capture timing."""
    config = AGENT_COMMANDS.get(agent_name)

    if config:
        cmd_template = config["template"]
        cmd = cmd_template.format(**config)
    else:
        # Generic fallback — assume the agent name IS the command
        cmd = f'{agent_name} "Read TASK.md and complete the task. Run tests with pytest."'

    print(f"  Running: {cmd}")
    print(f"  Workspace: {workspace}")
    print(f"  Time limit: {time_limit}s")

    start = time.time()
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            cwd=workspace,
            capture_output=True,
            text=True,
            timeout=time_limit,
        )
        elapsed = time.time() - start
        return {
            "success": result.returncode == 0,
            "elapsed": elapsed,
            "stdout": result.stdout[-2000:],
            "stderr": result.stderr[-1000:],
            "timed_out": False,
        }
    except subprocess.TimeoutExpired:
        elapsed = time.time() - start
        return {
            "success": False,
            "elapsed": elapsed,
            "stdout": "",
            "stderr": "TIMED OUT",
            "timed_out": True,
        }


def autorun_task(agent_name: str, task: dict, blind: bool = False) -> dict:
    """Auto-run a single task with a given agent."""
    task_id = task["id"]
    print(f"\n{'='*60}")
    print(f"  Task: {task['name']} ({task['difficulty']})")
    print(f"  Agent: {agent_name} {'[BLIND]' if blind else ''}")
    print(f"{'='*60}")

    workspace = prepare_workspace(task_id)

    if blind:
        strip_hints(workspace)
        print("  Blind mode: hints and TODOs stripped")

    # Baseline
    baseline = run_tests(workspace)
    print(f"  Baseline: {baseline['passed']} passed, {baseline['failed']} failed")

    # Run agent
    agent_result = run_agent(agent_name, workspace, task["time_limit_seconds"])
    elapsed = agent_result["elapsed"]

    if agent_result["timed_out"]:
        print(f"  TIMED OUT after {elapsed:.1f}s")

    # Post-agent tests
    post = run_tests(workspace)
    print(f"  Results: {post['passed']} passed, {post['failed']} failed")

    diff_lines = count_diff_lines(workspace, SCAFFOLDS_DIR / task_id)
    scores = score_task(task, post, diff_lines, elapsed)
    print(f"  Score: {scores['score']}/{scores['max_score']} ({scores['percentage']}%)")

    return {
        "task_id": task_id,
        "task_name": task["name"],
        "agent": agent_name,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "skipped": False,
        "blind_mode": blind,
        "baseline": baseline,
        "results": post,
        "scores": scores,
        "agent_output": {
            "timed_out": agent_result["timed_out"],
            "elapsed": round(elapsed, 1),
        },
    }


def main():
    parser = argparse.ArgumentParser(description="AI Agent Benchmark — Auto-runner")
    parser.add_argument("--agent", required=True, help="Agent name or CLI command")
    parser.add_argument("--task", help="Specific task ID")
    parser.add_argument("--all", action="store_true", help="Run all tasks")
    parser.add_argument("--blind", action="store_true", help="Strip hints and TODOs")
    args = parser.parse_args()

    manifest = load_manifest()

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
    for task in tasks:
        result = autorun_task(args.agent, task, blind=args.blind)
        results.append(result)

    suffix = "_blind" if args.blind else ""
    summary = save_results(f"{args.agent}{suffix}", results)

    print(f"\n{'='*60}")
    print(f"  AUTO-RUN COMPLETE — {args.agent}")
    print(f"{'='*60}")
    completed = [r for r in results if not r.get("skipped")]
    print(f"  Tasks: {len(completed)}")
    print(f"  Score: {summary['total_score']}/{summary['total_max']} ({summary['overall_percentage']}%)")
    print(f"  Blind: {'Yes' if args.blind else 'No'}")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
