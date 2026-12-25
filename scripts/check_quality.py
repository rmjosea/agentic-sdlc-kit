#!/usr/bin/env python3
"""Single fail-closed quality gate for a source checkout, also used in CI."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
COMMANDS = (
    ("Distribution", ["scripts/validate.py"]),
    ("Regression suite", ["-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py"]),
    ("Classic artifact IDs", [".agents/tools/check_artifact_ids.py", "scan", "--root", ".", "--format", "human"]),
    ("Shape A specifications", [".agents/tools/check_specs.py", "--root", "."]),
    ("Enforcement", [".agents/modules/enforcement/check.py", "--root", ".", "--format", "human"]),
    ("Complex event pipeline reference", ["-m", "unittest", "discover", "-s", "benchmarks/event_pipeline", "-p", "test_*.py"]),
    ("Complex reservations reference", ["-m", "unittest", "discover", "-s", "benchmarks/reservations", "-p", "test_*.py"]),
)

def main():
    failed = []
    for label, args in COMMANDS:
        print(f"\n=== {label} ===", flush=True)
        if subprocess.run([sys.executable, *args], cwd=ROOT, check=False).returncode:
            failed.append(label)
    print("\nGate: " + ("FAILED: " + ", ".join(failed) if failed else "PASS"))
    return int(bool(failed))

if __name__ == "__main__":
    raise SystemExit(main())
