"""Verify repeated evaluation scheduling, aggregation, and resume isolation."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import statistics
import unittest
from unittest.mock import patch

from steerdistill.benchmarks import evaluate_sdar as evaluator


class SerialPool:
    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def imap_unordered(self, fn, items, chunksize):
        return map(fn, items)


class WebShopRepeatsTest(unittest.TestCase):
    def test_six_full_repeats_and_resume(self):
        calls = []

        class Env:
            turn = 0
            done = False
            success = False
            score = 0.

            def __init__(self, benchmark, task):
                self.task = task

            def prompt(self):
                return str(self.task['task_id'])

            def step(self, response):
                self.done = True
                self.success = response == 'success'
                self.score = float(self.success)
                return {}

            def close(self):
                pass

        def generate(url, model, prompt, seed, training):
            task_id = int(prompt[0]['content'])
            run_seed = seed - task_id * 1009
            calls.append((run_seed, task_id))
            return ('success' if task_id < (350 + (run_seed - 42) * 5) else 'fail'), {}

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            argv = ['evaluate', '--benchmark', 'webshop', '--runtime', '/unused',
                    '--model', 'test', '--output', directory]
            with patch('sys.argv', argv), patch.object(evaluator, 'tasks', return_value=[{'task_id': i} for i in range(500)]), \
                 patch.object(evaluator, 'model_identity', return_value='test'), \
                 patch.object(evaluator, 'Runtime') as runtime, \
                 patch.object(evaluator.multiprocessing, 'get_context') as context, \
                 patch.object(evaluator, 'Environment', Env), patch.object(evaluator, 'generate', generate), \
                 contextlib.redirect_stdout(io.StringIO()):
                runtime.return_value.__enter__.return_value.url = 'local'
                context.return_value.Pool.side_effect = lambda _: SerialPool()
                evaluator.main()
                evaluator.main()  # Completed tasks must resume independently per repeat.
                self.assertEqual(len(calls), 3000)
                self.assertEqual(len(set(calls)), 3000)
                report = json.loads((root / 'scores.json').read_text())
                self.assertEqual(report['total_evaluations'], 3000)
                self.assertEqual(report['score'], 72.5)
                self.assertEqual(report['score_std'], statistics.stdev([70., 71., 72., 73., 74., 75.]))
                self.assertEqual([r['score'] for r in report['runs']], [70., 71., 72., 73., 74., 75.])
                for i in range(1, 7):
                    self.assertEqual(len(list((root / f'repeat_{i:02d}/tasks').glob('*.json'))), 500)
                with patch('sys.argv', argv + ['--seed', '99']):
                    with self.assertRaisesRegex(ValueError, 'inputs changed'):
                        evaluator.main()

    def test_reject_incomplete_full_split(self):
        with tempfile.TemporaryDirectory() as directory, \
             patch('sys.argv', ['evaluate', '--benchmark', 'webshop', '--runtime', '/unused', '--model', 'test', '--output', directory]), \
             patch.object(evaluator, 'tasks', return_value=[{'task_id': i} for i in range(499)]):
            with self.assertRaisesRegex(ValueError, '500 held-out'):
                evaluator.main()


if __name__ == '__main__':
    unittest.main()
