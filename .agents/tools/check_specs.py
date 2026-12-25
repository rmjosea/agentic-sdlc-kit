#!/usr/bin/env python3
"""Check active Shape A deltas, not the current behavior of software.

Exit 0 for no structural errors, 1 for structural errors (or overlaps when
explicitly strict), 2 for invalid invocation. Historical specs are excluded.
Read-only. Default overlap signals are advisory and require code inspection.
"""
from __future__ import annotations

import argparse
import re
import stat
import sys
from itertools import combinations
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from markdown_lines import visible_lines

AC = re.compile(r"\bAC-\d+\b", re.I)
ROW = re.compile(r"^\s*\|\s*(AC-\d+)\s*\|(.+)\|\s*$", re.I)
ACTIVE = {"draft", "review", "needs-work", "approved", "legacy-pending-review"}
INACTIVE = {"implemented", "archived", "superseded"}
AC_HEADING = re.compile(r"^#{2,6}\s+(AC-\d+)\b", re.I)

def ac_id(value: str) -> str:
    return f"AC-{int(value.split('-')[1]):02d}"

FEATURE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*")


def normalize(value: str) -> str:
    return " ".join(value.casefold().split())


def read(path: Path, root: Path, errors: list[str]) -> str:
    relative = path.relative_to(root)
    if any((root / Path(*relative.parts[:i])).is_symlink()
           for i in range(1, len(relative.parts) + 1)):
        errors.append(f"UNSAFE {relative}: symbolic link")
        return ""
    try:
        info = path.stat()
        if not stat.S_ISREG(info.st_mode):
            raise ValueError("not a regular file")
        if info.st_size > 2_000_000:
            raise ValueError("file exceeds 2 MB")
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeError, ValueError) as exc:
        errors.append(f"UNSUPPORTED {relative}: {exc}")
        return ""


def feature_delta(folder: Path, root: Path, errors: list[str]) -> tuple[dict[str, str], dict[str, str]] | None:
    """Return local criterion/contract data, or None for absent/historical spec."""
    flat, split = folder / "spec.md", folder / "spec"
    if split.is_symlink():
        errors.append(f"UNSAFE {folder.name}/spec: symbolic link")
        return None
    if flat.exists() or flat.is_symlink():
        if split.exists():
            errors.append(f"UNSUPPORTED {folder.name}: ambiguous spec layouts")
            return None
        main, children = flat, []
    elif split.is_dir():
        main = split / "00-overview.md"
        children = sorted(p for p in split.glob("*.md") if p != main)
        if any(p.is_dir() for p in split.iterdir()):
            errors.append(f"UNSUPPORTED {folder.name}: nested split spec")
    else:
        return None
    content = read(main, root, errors)
    fm = re.match(r"\A---[ \t]*\n(.*?)\n---[ \t]*\n", content, re.S)
    if not fm:
        errors.append(f"UNSUPPORTED {folder.name}: missing frontmatter")
        return None
    status = re.search(r"^status:[ \t]*([\w-]+)[ \t]*$", fm[1], re.M)
    if not status or status[1] not in ACTIVE | INACTIVE:
        errors.append(f"UNSUPPORTED {folder.name}: unknown status")
        return None
    if status[1] in INACTIVE:
        return None

    criteria, contracts = {}, {}

    def add_criterion(ident, body):
        ident = ac_id(ident)
        if ident in criteria:
            errors.append(f"DUPLICATE {folder.name}/{ident}: repeated criterion ID")
        criteria[ident] = normalize(body)

    for source in [content[fm.end():], *(read(p, root, errors) for p in children)]:
        in_contracts = False
        scenario_id = None
        scenario_lines = []

        def finish_scenario():
            if scenario_id is not None and scenario_lines:
                add_criterion(scenario_id, " ".join(scenario_lines))

        for line in visible_lines(source, include_fences=("gherkin",)):
            if line.lstrip().startswith("#"):
                finish_scenario()
                heading = AC_HEADING.match(line.lstrip())
                scenario_id = heading[1] if heading else None
                scenario_lines = []
                in_contracts = normalize(line.lstrip().lstrip("# ")) == "contracts"
            if scenario_id and re.match(r"^\s*(Scenario:|Given |When |Then |And |But )", line):
                scenario_lines.append(line.strip())
            match = ROW.match(line)
            if match:
                add_criterion(match[1], match[2])
            elif in_contracts and line.strip().startswith("|"):
                cells = [x.strip() for x in line.strip().strip("|").split("|")]
                if len(cells) != 2 or cells[0].lower() == "key" or set(cells[0]) <= {"-", ":", " "}:
                    continue
                key, value = normalize(cells[0]), cells[1].strip()
                if not key or not value:
                    errors.append(f"UNSUPPORTED {folder.name}: empty contract field")
                    continue
                if key in contracts and contracts[key] != value:
                    errors.append(f"CONFLICT {folder.name}: conflicting values within delta for {key}")
                contracts[key] = value
        finish_scenario()
    if not criteria:
        errors.append(f"UNSUPPORTED {folder.name}: no AC table rows or numbered Gherkin headings detected")
    for filename in ("plan.md", "tasks.md"):
        path = folder / filename
        split_path = folder / filename.removesuffix(".md")
        paths = []
        if path.exists() or path.is_symlink():
            paths = [path]
            if split_path.exists() or split_path.is_symlink():
                errors.append(f"UNSUPPORTED {folder.name}/{filename}: ambiguous layouts")
        elif split_path.is_symlink():
            errors.append(f"UNSAFE {folder.name}/{split_path.name}: symbolic link")
        elif split_path.is_dir():
            overview = split_path / "00-overview.md"
            paths = [overview, *sorted(p for p in split_path.glob("*.md") if p != overview)]
            if any(p.is_dir() for p in split_path.iterdir()):
                errors.append(f"UNSUPPORTED {folder.name}/{split_path.name}: nested split")
        if paths:
            refs = {ac_id(x) for document in paths
                    for line in visible_lines(read(document, root, errors)) for x in AC.findall(line)}
            for ident in sorted(criteria.keys() - refs):
                errors.append(f"COVERAGE {folder.name}/{filename}: missing {ident}")
            for ident in sorted(refs - criteria.keys()):
                errors.append(f"COVERAGE {folder.name}/{filename}: unknown {ident}")
    return criteria, contracts


def check(root: Path, feature: str | None = None) -> tuple[list[str], list[str], int]:
    errors, advisories, deltas = [], [], {}
    features = root / "features"
    if features.is_symlink():
        return ["UNSAFE features: symbolic link"], [], 0
    if not features.exists():
        return ([f"UNSUPPORTED {feature}: feature not found"] if feature else []), [], 0
    if not features.is_dir():
        return ["UNSUPPORTED features: not a directory"], [], 0
    if feature and not FEATURE.fullmatch(feature):
        return ["UNSAFE feature: expected a single feature directory name"], [], 0
    if feature and not (features / feature).is_dir():
        return [f"UNSUPPORTED {feature}: feature not found"], [], 0

    for folder in sorted(features.iterdir()):
        local = []
        delta = None
        if folder.is_symlink():
            local.append(f"UNSAFE features/{folder.name}: symbolic link")
        elif folder.is_dir():
            delta = feature_delta(folder, root, local)
        if feature is None or folder.name == feature:
            errors.extend(local)
            if feature and delta is None and not local:
                errors.append(f"UNSUPPORTED {feature}: no active delta (historical or absent)")
        elif local:
            # Other artifacts may be stale; report lack of comparison coverage,
            # without giving them authority over the selected change.
            advisories.append(f"UNSUPPORTED {folder.name}: other delta has structural findings")
        if delta is not None:
            deltas[folder.name] = delta

    for (left, (lcriteria, lcontracts)), (right, (rcriteria, rcontracts)) in combinations(deltas.items(), 2):
        if feature and feature not in (left, right):
            continue
        for lid, lbody in lcriteria.items():
            for rid, rbody in rcriteria.items():
                if lbody == rbody:
                    advisories.append(f"DUPLICATE {right}/{rid}: same criterion as {left}/{lid}")
        for key in sorted(lcontracts.keys() & rcontracts.keys()):
            if lcontracts[key] != rcontracts[key]:
                advisories.append(f"CONFLICT {right}: {key} differs from {left}")
    return sorted(set(errors)), sorted(set(advisories)), len(deltas)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--feature", help="Validate the named active feature; other deltas give advisory signals only.")
    parser.add_argument("--strict-overlap", action="store_true", help="Fail on advisory overlap for explicitly coordinated deltas.")
    args = parser.parse_args()
    if args.root.is_symlink() or not args.root.is_dir():
        print("UNSUPPORTED root: expected a real directory, not a symbolic link")
        return 2
    errors, advisories, count = check(args.root.resolve(), args.feature)
    for issue in errors:
        print(issue)
    for issue in advisories:
        print(f"ADVISORY {issue}")
    print(f"Shape A: {count} active deltas inspected; {len(errors)} structural findings, "
          f"{len(advisories)} advisories. Code and executed tests establish behavior; "
          "text overlap is not implementation proof.")
    return int(bool(errors or (args.strict_overlap and advisories)))


if __name__ == "__main__":
    raise SystemExit(main())
