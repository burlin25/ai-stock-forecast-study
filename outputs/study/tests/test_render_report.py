import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/render_report.py'
spec = importlib.util.spec_from_file_location('render_report', SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class ReportTests(unittest.TestCase):
    def test_empty_and_practice(self):
        for record in ({}, {'predictions': [{'mode': 'dry_run', 'rationale': 'PRIVATE'}]}):
            output = module.render(record)
            self.assertIn('No evaluation results yet', output)
            self.assertNotIn('PRIVATE', output)

    def test_partial_and_scored(self):
        output = module.render({'primary_mean_improvement': .01, 'daily': [
            {'session': '2026-11-06', 'planned': 30, 'published': 2, 'scored': 1,
             'pending_actual': 1, 'mean_improvement': .01}]})
        self.assertIn('2/30 published', output)
        self.assertIn('1.000%', output)
        self.assertIn('1 scored pairs', output)

    def test_escape_and_allowlist(self):
        output = module.render({'config': {'phase': '<script>alert(1)</script>',
                                          'secret': 'PRIVATE'}, 'run_log': ['PRIVATE']})
        self.assertNotIn('<script>', output)
        self.assertIn('&lt;script&gt;', output)
        self.assertNotIn('PRIVATE', output)

    def test_read_only_input_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'report.json'
            target = Path(directory) / 'report.html'
            source.write_text(json.dumps({'daily': []}))
            before = source.read_bytes()
            subprocess.run([sys.executable, str(SCRIPT), str(source), str(target)], check=True)
            self.assertEqual(before, source.read_bytes())
            result = subprocess.run([sys.executable, str(SCRIPT), str(source), str(target)], capture_output=True)
            self.assertNotEqual(result.returncode, 0)

    def test_synthetic_label(self):
        self.assertIn('SYNTHETIC EXAMPLE', module.render({}, True))
