#!/usr/bin/env python3
"""Shared Shape A Markdown task parsing and read-only schedule preview.

The preview never launches or verifies an agent. The parser reports declared
task state, not actual implementation status. Use --dry-run to display a schedule.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path
from typing import NamedTuple, Iterator

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from markdown_lines import visible_lines

TASK = re.compile(r"^-\s+\[([ xX])\]\s+\*\*(T[0-9]+)\*\*")
HEADER = re.compile(r"^###\s+`?([A-Za-z0-9_.-]+)`?")
MODALITY = re.compile(r"\[(A|I|\*)\]")
IMPACT = re.compile(r"\b(accion|analisis|verificacion)\b")
REPO = re.compile(r"repo:\s*`?([A-Za-z0-9_.-]+)`?")
EFFORT = re.compile(r"@effort:(low|med|high)")


class Task(NamedTuple):
    id: str
    checked: bool
    repo: str
    modality: str
    impact: str
    effort: str
    blocked: bool


def match_or(pattern: re.Pattern[str], line: str, default: str) -> str:
    match = pattern.search(line)
    return match[1] if match else default


def parse_tasks(text: str, default_repo: str = "current") -> Iterator[Task]:
    """Read declared tasks, including blocked tasks, but excluding code examples."""
    repo, blocked = default_repo, False
    for line in visible_lines(text):
        if line.startswith("## "):
            blocked = line.startswith("## Bloqueadas")
            repo = default_repo
        header = HEADER.match(line)
        if header:
            repo = header[1]
            continue
        match = TASK.match(line)
        if not match:
            continue
        impact = match_or(IMPACT, line, "accion")
        yield Task(match[2], match[1].lower() == "x", match_or(REPO, line, repo),
                   match_or(MODALITY, line, "*"), impact,
                   match_or(EFFORT, line, "high" if impact == "verificacion" else "med"),
                   blocked)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tasks_file", nargs="?", type=Path)
    parser.add_argument("--repo")
    parser.add_argument("--tasks")
    parser.add_argument("--only-autonomous", action="store_true")
    parser.add_argument("--tool", choices=("codex", "claude", "devin", "gemini"),
                        default=os.environ.get("RALPH_TOOL", "codex"))
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    if args.tasks_file is None:
        parser.print_help()
        return 0
    if not args.dry_run:
        parser.error("preview-only; use --dry-run. Live execution requires a validated runtime.")
    if args.tool not in ("codex", "claude", "devin", "gemini"):
        parser.error("invalid tool family")
    try:
        if not args.tasks_file.is_file():
            raise ValueError("tasks file must be a regular file")
        tasks = list(parse_tasks(args.tasks_file.read_text(encoding="utf-8")))
    except (OSError, UnicodeError, ValueError) as exc:
        parser.error(str(exc))
    wanted = {t.strip() for t in (args.tasks or "").split(",") if t.strip()}
    selected = [task for task in tasks if not task.checked and not task.blocked
                and (not args.repo or task.repo == args.repo)
                and (not wanted or task.id in wanted)]
    if not selected:
        print(f"No matching unchecked tasks (- [ ]) found in {args.tasks_file}.")
        return 0
    print(f"=== Clean-context schedule preview (tool={args.tool}) ===")
    for task in selected:
        if task.modality == "I" or (args.only_autonomous and task.modality != "A"):
            print(f"[PAUSE] Task {task.id} ({task.repo}) is marked [{task.modality}]. Stopping.")
            return 0
        print(f"[DRY-RUN] Task {task.id} | repo={task.repo} | modality=[{task.modality}] | impact={task.impact} | effort={task.effort}")
    print("=== Preview complete; no tasks executed ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
