#!/usr/bin/env python3
"""Execution telemetry collector and empirical benchmark report generator.

Invocation::

    python3 .agents/tools/metrics_report.py --root ROOT \
        [--tasks PATH] [--metrics-jsonl PATH] [--format human|json]

Summarizes task completion progress from ``tasks.md`` and execution telemetry
from separately recorded ``metrics.jsonl`` attempt observations to measure:
- Total tasks, completed ``[x]`` tasks, and breakdown by repository and modality
  (``[A]``, ``[I]``, ``[*]``).
- Recorded agent sessions, first-attempt pass rate and elapsed duration. The
  report does not verify claims in the telemetry or estimate unmeasured savings.

The command is read-only and uses only the Python 3 standard library.
Exit 0 on success, 2 on invalid arguments.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Optional


sys.dont_write_bytecode = True

sys.path.insert(0, str(Path(__file__).resolve().parent))
from task_schedule import parse_tasks


def _parse_tasks_file(tasks_path: Path) -> dict[str, Any]:
    tasks = list(parse_tasks(tasks_path.read_text(encoding="utf-8"), default_repo="default"))
    by_modality = {"A": 0, "I": 0, "*": 0}
    by_repo: dict[str, dict[str, int]] = {}
    for task in tasks:
        by_modality[task.modality] += 1
        stats = by_repo.setdefault(task.repo, {"total": 0, "done": 0})
        stats["total"] += 1
        stats["done"] += int(task.checked)
    completed = sum(task.checked for task in tasks)
    return {
        "total_tasks": len(tasks),
        "completed_tasks": completed,
        "pending_tasks": len(tasks) - completed,
        "by_modality": by_modality,
        "by_repo": by_repo,
    }


def _parse_metrics_jsonl(metrics_path: Path) -> dict[str, Any]:
    if not metrics_path.is_file():
        return {
            "sessions_executed": 0,
            "tasks_passed": 0,
            "pass_at_1_count": 0,
            "pass_at_1_rate": None,
            "metrics_available": False,
            "circuit_breaker_stops": None,
            "total_duration_sec": 0,
            "first_attempt_count": 0,
            "legacy_env_iterations_saved": None,
        }

    records: list[dict[str, Any]] = []
    for line_no, raw in enumerate(metrics_path.read_text(encoding="utf-8").splitlines(), 1):
        stripped = raw.strip()
        if not stripped:
            continue
        try:
            row = json.loads(stripped)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid telemetry JSON at line {line_no}.") from exc
        if (not isinstance(row, dict) or not isinstance(row.get("task_id"), str)
                or not row["task_id"] or not isinstance(row.get("repo"), str)
                or not row["repo"] or row.get("status") not in ("passed", "failed")
                or type(row.get("attempt")) is not int or row["attempt"] < 1
                or type(row.get("duration_sec")) is not int or row["duration_sec"] < 0):
            raise ValueError(f"Invalid telemetry record at line {line_no}.")
        records.append(row)

    sessions = len(records)
    passed_Attempt1 = sum(
        1 for r in records if r.get("status") == "passed" and r.get("attempt") == 1
    )
    passed_total = sum(1 for r in records if r.get("status") == "passed")
    # Failure counts alone cannot establish that a runner actually stopped.
    cb_stops = None
    total_duration = sum(int(r.get("duration_sec", 0)) for r in records)
    first_attempts = sum(1 for r in records if r["attempt"] == 1)
    pass_rate = round(passed_Attempt1 / first_attempts * 100.0, 1) if first_attempts else None

    return {
        "sessions_executed": sessions,
        "metrics_available": bool(records),
        "tasks_passed": passed_total,
        "pass_at_1_count": passed_Attempt1,
        "pass_at_1_rate": pass_rate,
        "circuit_breaker_stops": cb_stops,
        "total_duration_sec": total_duration,
        "first_attempt_count": first_attempts,
        "legacy_env_iterations_saved": None,
    }


def build_metrics_report(
    root: Path | str,
    tasks_rel: Optional[str] = None,
    metrics_rel: Optional[str] = None,
) -> dict[str, Any]:
    """Build a deterministic telemetry summary from tasks.md and metrics.jsonl."""
    root_path = Path(root).resolve()
    if not root_path.is_dir():
        raise ValueError(f"Root directory not found: {root}")

    tasks_summary: Optional[dict[str, Any]] = None
    if tasks_rel is not None:
        tpath = (root_path / tasks_rel).resolve()
        if not tpath.is_relative_to(root_path) or not tpath.is_file():
            raise ValueError(f"Tasks file not found: {tasks_rel}")
        tasks_summary = _parse_tasks_file(tpath)

    mpath = (root_path / (metrics_rel or ".work/metrics.jsonl")).resolve()
    if not mpath.is_relative_to(root_path):
        raise ValueError("Metrics path must stay inside the repository.")
    telemetry = _parse_metrics_jsonl(mpath)

    return {
        "valid": True,
        "tasks_summary": tasks_summary,
        "telemetry": telemetry,
    }


def _render(report: dict[str, Any], output_format: str) -> str:
    if output_format == "json":
        return json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if not report.get("valid", False):
        return f"Metrics report error: {report.get('error', 'Invalid invocation')}\n"

    lines = ["=== Agentic SDLC Telemetry & Benchmark Report ==="]
    ts = report.get("tasks_summary")
    if ts:
        lines.append(
            f"Tasks: {ts['completed_tasks']}/{ts['total_tasks']} done "
            f"(Modality: [A]={ts['by_modality'].get('A', 0)}, "
            f"[I]={ts['by_modality'].get('I', 0)}, "
            f"[*]={ts['by_modality'].get('*', 0)})"
        )
        for repo, counts in ts["by_repo"].items():
            lines.append(f"  - repo {repo}: {counts['done']}/{counts['total']} [x]")
    tel = report["telemetry"]
    rate = (f"{tel['pass_at_1_rate']}% ({tel['pass_at_1_count']}/{tel['first_attempt_count']})"
            if tel["pass_at_1_rate"] is not None else "not measured")
    lines.extend([
        f"Recorded agent sessions: {tel['sessions_executed']}",
        f"Recorded first-attempt pass rate: {rate}",
        "Circuit breaker stops and saved iterations: not measured.",
        f"Total execution time: {tel['total_duration_sec']}s",
    ])
    return "\n".join(lines) + "\n"


def _help() -> str:
    return (
        "Usage: metrics_report.py --root ROOT [--tasks PATH] "
        "[--metrics-jsonl PATH] [--format human|json]\n"
        "Read-only telemetry collector and benchmark report generator.\n"
    )


def main(argv: Optional[list[str]] = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args in (["-h"], ["--help"]):
        sys.stdout.write(_help())
        return 0

    root: Optional[str] = None
    tasks_rel: Optional[str] = None
    metrics_rel: Optional[str] = None
    output_format = "human"

    idx = 0
    while idx < len(args):
        arg = args[idx]
        if idx + 1 >= len(args):
            sys.stdout.write(_render({"valid": False, "error": "Invalid arguments."}, output_format))
            return 2
        val = args[idx + 1]
        if arg == "--root":
            root = val
        elif arg == "--tasks":
            tasks_rel = val
        elif arg == "--metrics-jsonl":
            metrics_rel = val
        elif arg == "--format" and val in {"human", "json"}:
            output_format = val
        else:
            sys.stdout.write(_render({"valid": False, "error": f"Unknown option: {arg}"}, output_format))
            return 2
        idx += 2

    if root is None:
        sys.stdout.write(_render({"valid": False, "error": "--root is required."}, output_format))
        return 2

    try:
        report = build_metrics_report(root, tasks_rel, metrics_rel)
    except Exception as exc:
        sys.stdout.write(_render({"valid": False, "error": str(exc)}, output_format))
        return 2

    sys.stdout.write(_render(report, output_format))
    return 0


if __name__ == "__main__":
    sys.exit(main())
