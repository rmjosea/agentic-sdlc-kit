"""Acceptance tests for actual code-first integrity and shared task semantics."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / ".agents/tools"


class CodeFirstTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def spec(self, name, value, status="approved", criterion="reserve atomically"):
        folder = self.root / "features" / name
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "spec.md").write_text(
            f"---\ntype: spec\nstatus: {status}\nupdated: 2026-12-25\n---\n"
            f"## Acceptance criteria\n| ID | Then |\n|---|---|\n| AC-01 | {criterion} |\n"
            f"## Contracts\n| Key | Value |\n|---|---|\n| inventory.quantity | {value} |\n")
        return folder

    def run_check(self, *args):
        return subprocess.run([sys.executable, str(TOOLS / "check_specs.py"),
                               "--root", str(self.root), *args], capture_output=True, text=True)

    def test_historical_spec_is_not_current_behavior(self):
        self.spec("001-old", "integer", "implemented")
        self.spec("002-new", "decimal")
        result = self.run_check("--feature", "002-new")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("CONFLICT", result.stdout)

    def test_pending_overlap_advisory_and_opt_in_strict(self):
        self.spec("001-one", "integer")
        self.spec("002-two", "decimal")
        result = self.run_check("--feature", "002-two")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("CONFLICT", result.stdout)
        self.assertIn("DUPLICATE", result.stdout)
        self.assertIn("ADVISORY", result.stdout)
        result = self.run_check("--feature", "002-two", "--strict-overlap")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)

    def test_selected_scope_does_not_inherit_unrelated_errors(self):
        good = self.spec("001-good", "integer")
        bad = self.spec("002-bad", "integer", criterion="separate")
        (bad / "plan.md").write_text("missing references")
        self.assertEqual(self.run_check("--feature", good.name).returncode, 0)
        self.assertEqual(self.run_check("--feature", bad.name).returncode, 1)
        self.assertNotEqual(self.run_check("--feature", "../bad").returncode, 0)

    def test_fenced_examples_do_not_satisfy_traceability(self):
        folder = self.spec("001-one", "int")
        (folder / "plan.md").write_text("# Plan\n```\nAC-01\n```\n")
        self.assertEqual(self.run_check("--feature", folder.name).returncode, 1)

    def test_task_preview_and_metrics_share_parser(self):
        tasks = self.root / "tasks.md"
        tasks.write_text(
            "### backend\n- [x] **T01** · [A] · accion\n"
            "```md\n- [ ] **T99** · [A] · accion\n```\n"
            "- [ ] **T02** · [A] · verificacion\n"
            "## Bloqueadas\n- [ ] **T03** · [A] · accion\n"
            "## Ready\n### backend\n- [ ] **T04** · [I] · accion\n")
        metric = subprocess.run([sys.executable, str(TOOLS / "metrics_report.py"),
                                 "--root", str(self.root), "--tasks", "tasks.md", "--format", "json"],
                                capture_output=True, text=True)
        self.assertEqual(metric.returncode, 0, metric.stderr)
        summary = json.loads(metric.stdout)["tasks_summary"]
        self.assertEqual(summary["total_tasks"], 4)
        self.assertEqual(summary["completed_tasks"], 1)
        preview = subprocess.run(["bash", str(TOOLS / "ralph-loop.sh"), str(tasks), "--dry-run"],
                                 capture_output=True, text=True)
        self.assertEqual(preview.returncode, 0, preview.stderr)
        self.assertIn("T02", preview.stdout)
        self.assertIn("T04", preview.stdout)
        self.assertNotIn("T99", preview.stdout)
        self.assertNotIn("T03", preview.stdout)

    def test_nonregular_files_do_not_block_on_read(self):
        folder = self.spec("001-one", "int")
        (folder / "plan.md").mkdir()
        result = self.run_check("--feature", folder.name)
        self.assertEqual(result.returncode, 1)
        self.assertIn("UNSUPPORTED", result.stdout)

    def test_canonical_gherkin_and_split_plan(self):
        folder = self.spec("001-one", "int")
        (folder / "spec.md").write_text(
            "---\ntype: spec\nstatus: approved\n---\n## Criterios de aceptación\n"
            "### AC-1 — Reserve\n```gherkin\nScenario: reserve\n  Given stock\n  When reserve\n  Then atomic\n```\n")
        plan = folder / "plan"
        plan.mkdir()
        (plan / "00-overview.md").write_text("# Plan\n")
        chapter = plan / "01-design.md"
        chapter.write_text("AC-01\n")
        self.assertEqual(self.run_check("--feature", folder.name).returncode, 0)
        chapter.write_text("Missing criterion\n")
        self.assertEqual(self.run_check("--feature", folder.name).returncode, 1)

    def test_canonical_task_repo_heading(self):
        tasks = self.root / "tasks.md"
        tasks.write_text("### `backend`\n- [ ] **T01** — Do · `backend` · accion · [A] · -> AC-1\n")
        preview = subprocess.run(["bash", str(TOOLS / "ralph-loop.sh"), str(tasks),
                                  "--repo", "backend", "--dry-run"], capture_output=True, text=True)
        self.assertIn("T01", preview.stdout)
        metric = subprocess.run([sys.executable, str(TOOLS / "metrics_report.py"),
                                 "--root", str(self.root), "--tasks", "tasks.md", "--format", "json"],
                                capture_output=True, text=True)
        self.assertIn("backend", json.loads(metric.stdout)["tasks_summary"]["by_repo"])

    def test_code_discovery_does_not_rank_historical_specs_as_source(self):
        folder = self.spec("001-old", "int", "implemented", criterion="specialIdentifier")
        (self.root / "app.py").write_text("def specialIdentifier(): return 42\n")
        result = subprocess.run([sys.executable, str(TOOLS / "context_search.py"),
                                 "--root", str(self.root), "--scope", "code", "--query", "specialIdentifier",
                                 "--format", "json"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0)
        paths = {item["path"] for item in json.loads(result.stdout)["results"]}
        self.assertIn("app.py", paths)
        self.assertNotIn(str((folder / "spec.md").relative_to(self.root)), paths)
