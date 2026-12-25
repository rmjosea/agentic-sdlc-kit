"""One public skill per workflow responsibility; safe installation migration."""
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RETIRED = {"shape-idea", "save-output", "plan-feature", "breakdown-tasks"}
CANONICAL = {"drill-docs", "write-spec", "plan", "decompose-tasks"}


class SkillConsolidationTests(unittest.TestCase):
    def test_single_entrypoint_and_two_formats(self):
        data = json.loads((ROOT / ".agents/kit-catalog.json").read_text())
        all_skills = set(data["profiles"]["full"]["skills"])
        self.assertEqual(len(all_skills), 16)
        self.assertTrue(CANONICAL <= set(data["profiles"]["default"]["skills"]))
        self.assertFalse(RETIRED & all_skills)
        for name in RETIRED:
            self.assertFalse((ROOT / ".agents/skills" / name).exists())
        for skill, asset in (("write-spec", "spec"), ("plan", "plan"), ("decompose-tasks", "tasks")):
            assets = ROOT / ".agents/skills" / skill / "assets"
            self.assertTrue((assets / f"{asset}.shape-a.template.md").is_file())
            self.assertTrue((assets / f"{asset}.v2.template.md").is_file())

    def test_fresh_profiles_no_retired_skills(self):
        with tempfile.TemporaryDirectory() as tmp:
            for profile, count in (("default", 13), ("full", 16)):
                dest = Path(tmp) / profile
                dest.mkdir()
                subprocess.run(["git", "init", "-q", str(dest)], check=True)
                result = subprocess.run([sys.executable, str(ROOT / "scripts/install.py"), str(dest), "--profile", profile], capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                names = {path.name for path in (dest / ".agents/skills").iterdir()}
                self.assertEqual(len(names), count)
                self.assertFalse(RETIRED & names)

    def test_upgrade_retires_only_unchanged_owned_skill_and_preserves_modified(self):
        from scripts.install import hash_path, main
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            subprocess.run(["git", "init", "-q", str(dest)], check=True)
            cmd = [sys.executable, str(ROOT / "scripts/install.py"), str(dest), "--profile", "full"]
            self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            manifest_path = dest / ".agents/agentic-sdlc-kit.json"
            old = dest / ".agents/skills/shape-idea"
            old.mkdir()
            (old / "SKILL.md").write_text("old skill")
            manifest = json.loads(manifest_path.read_text())
            manifest["components"].append({"kind":"skill", "name":"shape-idea", "path":".agents/skills/shape-idea", "ownership":"managed", "sha256":hash_path(old)})
            manifest_path.write_text(json.dumps(manifest))
            preview = subprocess.run(cmd + ["--dry-run"], capture_output=True, text=True)
            self.assertEqual(preview.returncode, 0, preview.stdout + preview.stderr)
            self.assertIn("retire:", preview.stdout)
            self.assertTrue(old.exists())
            (old / "SKILL.md").write_text("customized")
            result = subprocess.run(cmd, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual((old / "SKILL.md").read_text(), "customized")
            (old / "SKILL.md").write_text("old skill")
            old_manifest = manifest_path.read_bytes()
            def fail(event, path):
                if event == "before-manifest":
                    raise OSError("injected retirement rollback")
            output = io.StringIO()
            self.assertEqual(main([str(dest), "--profile", "full"], interactive=False, output_stream=output, failure_injector=fail), 1)
            self.assertIn("rolled back", output.getvalue().lower())
            self.assertEqual((old / "SKILL.md").read_text(), "old skill")
            self.assertEqual(manifest_path.read_bytes(), old_manifest)
            result = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertFalse(old.exists())
            self.assertNotIn("shape-idea", [x["name"] for x in json.loads(manifest_path.read_text())["components"]])

    def test_kept_conflicting_successor_cannot_retire_working_skill(self):
        from scripts.install import hash_path
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            subprocess.run(["git", "init", "-q", str(dest)], check=True)
            cmd = [sys.executable, str(ROOT / "scripts/install.py"), str(dest), "--profile", "default"]
            self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            manifest_path = dest / ".agents/agentic-sdlc-kit.json"
            old = dest / ".agents/skills/plan-feature"
            old.mkdir()
            (old / "SKILL.md").write_text("working legacy plan")
            successor = dest / ".agents/skills/plan/SKILL.md"
            successor.write_text("custom calendar plan")
            manifest = json.loads(manifest_path.read_text())
            manifest["components"] = [c for c in manifest["components"] if c["name"] != "plan"]
            manifest["components"].append({"kind": "skill", "name": "plan-feature", "path": ".agents/skills/plan-feature", "ownership": "managed", "sha256": hash_path(old)})
            manifest_path.write_text(json.dumps(manifest))
            previous = manifest_path.read_bytes()
            for flags in (["--dry-run"], []):
                result = subprocess.run(cmd + ["--on-conflict", "keep"] + flags, capture_output=True, text=True)
                self.assertNotEqual(result.returncode, 0, result.stdout)
                self.assertEqual((old / "SKILL.md").read_text(), "working legacy plan")
                self.assertEqual(successor.read_text(), "custom calendar plan")
                self.assertEqual(manifest_path.read_bytes(), previous)
