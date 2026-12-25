#!/usr/bin/env python3
"""Create a fresh, isolated agent evaluation checkout with immutable public tests."""
import argparse
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASES = {
    "reservations": ("reservations.py", "test_reservations.py",
                     "class Conflict(Exception): pass\nclass OutOfStock(Exception): pass\nclass Store: pass\n"),
    "event_pipeline": ("pipeline.py", "test_pipeline.py",
                       "def migrate(db): raise NotImplementedError\ndef consume(db, event): raise NotImplementedError\n"),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=CASES)
    parser.add_argument("target", type=Path)
    parser.add_argument("--profile", choices=["default", "full"], default="full")
    args = parser.parse_args()
    target = args.target.absolute()
    if target.exists() or target.is_symlink():
        parser.error("target must not exist; each evaluation needs a fresh checkout")
    target.mkdir(parents=True)
    subprocess.run(["git", "init", "-q", str(target)], check=True)
    subprocess.run([sys.executable, str(ROOT / "scripts/install.py"), str(target),
                    "--profile", args.profile], check=True)
    implementation, _tests, stub = CASES[args.case]
    shutil.copyfile(ROOT / "benchmarks" / args.case / "TASK.md", target / "TASK.md")
    fixture = ROOT / "benchmarks" / args.case
    for test_file in sorted(fixture.glob("test_*.py")):
        shutil.copyfile(test_file, target / test_file.name)
        print(f"Test SHA-256 {test_file.name}: {hashlib.sha256(test_file.read_bytes()).hexdigest()}")
    if (fixture / "features").is_dir():
        shutil.copytree(fixture / "features", target / "features", ignore=shutil.ignore_patterns("implementation-report.md"))
    (target / implementation).write_text(stub, encoding="utf-8")
    print(f"Prepared {target}. Run an agent there, then compare tests against the source fixture and run unittest discovery.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
