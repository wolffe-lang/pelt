#!/usr/bin/env python3
"""Fixture checks for the array-to-function CPU record. No shell is run."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


CHECK = Path(__file__).with_name('check-array-call.py')


class Calls(unittest.TestCase):
    def run_check(self, arrays, guards):
        with tempfile.TemporaryDirectory() as root:
            for name, rows in [('array', arrays), ('guard', guards)]:
                if rows is not None:
                    (Path(root) / f'selected-{name}.jsonl').write_text(
                        ''.join(json.dumps(r) + '\n' for r in rows))
            p = subprocess.run([sys.executable, '-I', str(CHECK), '--results', root],
                               text=True, capture_output=True, timeout=10)
        self.assertEqual(p.stderr, '')
        self.assertEqual(len(p.stdout.splitlines()), 2)
        return p.returncode, p.stdout

    def rows(self, cpu=101):
        return [{'round': i, 'values': {'rows': [1000, 100, 20], 'rows-copy': [999, 99, 20],
                                         'fix': [1, 10000 if i < 0 else cpu, 20]}}
                for i in range(-2, 18)]

    def test_both_bounded_independently(self):
        status, text = self.run_check(self.rows(), self.rows())
        self.assertEqual(status, 0)
        self.assertEqual(text.count('cpu=1.010000 same_binary=0.990000'), 2)
        for i, row in enumerate(('array', 'guard')):
            arms = [self.rows(), self.rows()]
            arms[i] = self.rows(130)
            status, text = self.run_check(*arms)
            self.assertEqual(status, 1)
            self.assertIn('FAIL array-call-' + row, text)

    def test_bad_records_cannot_hide_a_missing_row(self):
        missing = self.rows()
        del missing[3]['values']['rows-copy']
        duplicate = self.rows()
        duplicate[-1]['round'] = 16
        invalid = self.rows()
        invalid[3]['values']['fix'][1] = 0
        for rows in (None, self.rows()[:-1], missing, duplicate, invalid):
            status, text = self.run_check(rows, self.rows())
            self.assertEqual(status, 1)
            self.assertIn('FAIL array-call-array record:', text)
            self.assertIn('PASS array-call-guard', text)


if __name__ == '__main__':
    unittest.main()
