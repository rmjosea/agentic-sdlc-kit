"""Regression cases for portable research and cross-feature contracts."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / ".agents/tools/check_specs.py"
PROTOCOL = ".agents/conventions/research-and-evidence.md"


class IntegrityUpgrade(unittest.TestCase):
    def test_protocol_distributed_and_referenced(self):
        catalog = json.loads((ROOT / ".agents/kit-catalog.json").read_text())
        self.assertIn(PROTOCOL, catalog["global_resources"])
        self.assertTrue((ROOT / PROTOCOL).is_file())
        for name in ("shape-idea", "drill-docs", "judge-spec", "plan-feature",
                     "plan", "implement", "review"):
            self.assertIn("research-and-evidence.md",
                          (ROOT / f".agents/skills/{name}/SKILL.md").read_text(), name)

    def test_cross_spec_conflicts_and_traceability(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, value in (("001-stock", "integer"), ("002-order", "string")):
                folder = root / "features" / name
                folder.mkdir(parents=True)
                (folder / "spec.md").write_text(
                    "---\ntype: spec\nstatus: approved\nupdated: 2026-12-25\n---\n"
                    "## Acceptance criteria\n| ID | Given | When | Then |\n"
                    "|---|---|---|---|\n| AC-01 | stock | reserve | atomic |\n"
                    f"## Contracts\n| Key | Value |\n|---|---|\n| stock.quantity | {value} |\n")
            folder = root / "features/002-order"
            (folder / "plan.md").write_text("## Plan\nNo traceability\n")
            result = subprocess.run([sys.executable, str(TOOL), "--root", tmp],
                                    capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            for diagnostic in ("CONFLICT", "COVERAGE", "DUPLICATE"):
                self.assertIn(diagnostic, result.stdout)
            (folder / "spec.md").write_text(
                (folder / "spec.md").read_text().replace("string", "integer")
                .replace("stock | reserve | atomic", "order | cancel | restored"))
            (folder / "plan.md").write_text("## Plan\nAC-01\n")
            result = subprocess.run([sys.executable, str(TOOL), "--root", tmp],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_missing_criteria_and_symlinks_are_not_success(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "features/001-test"
            folder.mkdir(parents=True)
            (folder / "spec.md").write_text("---\ntype: spec\nstatus: approved\n---\n# No criteria")
            result = subprocess.run([sys.executable, str(TOOL), "--root", tmp],
                                    capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("UNSUPPORTED", result.stdout)
            (folder / "spec.md").unlink()
            (folder / "spec.md").symlink_to("/nonexistent")
            result = subprocess.run([sys.executable, str(TOOL), "--root", tmp],
                                    capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("UNSAFE", result.stdout)
