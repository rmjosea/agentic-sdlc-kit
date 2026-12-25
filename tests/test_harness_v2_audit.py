"""Regression scenarios for the experimental harness-v2 helpers."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from tests.test_new_tools import _load_tool, ROOT


class HarnessV2AuditTests(unittest.TestCase):
    def test_context_does_not_verify_paths_in_sibling_repositories(self):
        tool = _load_tool('context_search')
        with tempfile.TemporaryDirectory() as tmp:
            parent = Path(tmp)
            root = parent / 'repo'
            (root / 'vault').mkdir(parents=True)
            (parent / 'other').mkdir()
            (parent / 'other' / 'private.py').write_text('pass')
            (root / 'vault' / 'offer.md').write_text('# Offer\n`other/private.py`')
            hit = tool.search_context(root, ['offer'])['results'][0]
            self.assertNotIn('other/private.py', hit['verified_code_paths'])
            self.assertIn('other/private.py', hit['unverified_code_paths'])

    def test_context_rejects_external_configured_vault(self):
        tool = _load_tool('context_search')
        with tempfile.TemporaryDirectory() as tmp:
            parent = Path(tmp)
            root = parent / 'repo'
            (root / '.agents').mkdir(parents=True)
            (parent / 'outside').mkdir()
            (parent / 'outside' / 'secret.md').write_text('private')
            (root / '.agents' / 'project.json').write_text(json.dumps({'roots': {'domain_context': '../outside'}}))
            with self.assertRaises(ValueError):
                tool.search_context(root, ['private'])

    def test_context_vault_scope_does_not_silently_change_to_code(self):
        tool = _load_tool('context_search')
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'offer.tsx').write_text('const offer = 1')
            with self.assertRaises(ValueError):
                tool.search_context(root, ['offer'], scope='vault')
            self.assertEqual(len(tool.search_context(root, ['offer'], scope='code')['results']), 1)

    def test_companions_reports_missing_endpoint_and_not_substring_field(self):
        tool = _load_tool('check_companions')
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'feature').mkdir()
            (root / 'feature' / 'api.md').write_text('POST /api/offers\n- `reasonCode`: string\n')
            (root / 'handler.py').write_text('otherreasonCode = 1\n')
            report = tool.verify_companions(root, 'feature')
            kinds = {x['kind'] for x in report['findings']}
            self.assertIn('MISSING_ENDPOINT', kinds)
            self.assertIn('MISSING_CONTRACT_FIELD', kinds)

    def test_companions_rejects_feature_path_escape(self):
        tool = _load_tool('check_companions')
        with tempfile.TemporaryDirectory() as tmp:
            parent = Path(tmp)
            (parent / 'repo').mkdir()
            (parent / 'outside').mkdir()
            with self.assertRaises(ValueError):
                tool.verify_companions(parent / 'repo', '../outside')

    def test_companions_ignores_harness_and_test_fixtures(self):
        tool = _load_tool('check_companions')
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'feature').mkdir()
            (root / 'feature' / 'test-plan.md').write_text('data-testid="submit-offer"')
            (root / 'tests').mkdir()
            (root / 'tests' / 'fixture.py').write_text('html = \'<div data-testid="submit-offer">\'')
            (root / '.agents').mkdir()
            (root / '.agents' / 'example.py').write_text('html = \'<div data-testid="submit-offer">\'')
            (root / 'handler.py').write_text('label = "submit-offer"')
            result = tool.verify_companions(root, 'feature')
            self.assertIn('MISSING_DATA_TESTID', {x['kind'] for x in result['findings']})

    def test_metrics_marks_missing_data_unmeasured(self):
        tool = _load_tool('metrics_report')
        with tempfile.TemporaryDirectory() as tmp:
            result = tool.build_metrics_report(Path(tmp))['telemetry']
            self.assertIsNone(result['pass_at_1_rate'])
            self.assertFalse(result['metrics_available'])

    def test_metrics_first_attempt_rate_includes_unsuccessful_tasks(self):
        tool = _load_tool('metrics_report')
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rows = [{'task_id': 'T01', 'repo': 'a', 'status': 'passed', 'attempt': 1, 'duration_sec': 1},
                    {'task_id': 'T02', 'repo': 'a', 'status': 'failed', 'attempt': 1, 'duration_sec': 1}]
            (root / 'metrics.jsonl').write_text('\n'.join(map(json.dumps, rows)))
            result = tool.build_metrics_report(root, metrics_rel='metrics.jsonl')['telemetry']
            self.assertEqual(result['pass_at_1_rate'], 50.0)
            self.assertEqual(result['first_attempt_count'], 2)
            self.assertIsNone(result['legacy_env_iterations_saved'])

    def test_metrics_rejects_invalid_record_instead_of_silent_data_loss(self):
        tool = _load_tool('metrics_report')
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'metrics.jsonl').write_text('{broken\n')
            with self.assertRaises(ValueError):
                tool.build_metrics_report(root, metrics_rel='metrics.jsonl')

    def test_runner_execution_is_blocked_pending_secure_runtime(self):
        runner = ROOT / '.agents' / 'tools' / 'ralph-loop.sh'
        text = runner.read_text()
        for forbidden in ('--dangerously-bypass-approvals-and-sandbox', 'bypassPermissions', '--approval-mode=yolo', '--permission-mode dangerous'):
            self.assertNotIn(forbidden, text)
        with tempfile.TemporaryDirectory() as tmp:
            task = Path(tmp) / 'tasks.md'
            task.write_text('- [ ] **T01** · `[A]` · `accion` · `repo: repo`\n')
            result = subprocess.run(['bash', str(runner), str(task)], capture_output=True, text=True, timeout=5)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('preview-only', result.stderr)
