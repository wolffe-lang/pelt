#!/usr/bin/env python3
"""Diagnostic wiring/emission controls, not a substitute for hosted measurements."""
import copy
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('release_contract', Path(__file__).with_name('release-diagnostic-contract.py'))
contract = importlib.util.module_from_spec(spec)
spec.loader.exec_module(contract)


def fixture():
    return dict(schema='pelt-release-diagnostic-v1', status='measured', architecture='arm64',
                source_head='a'*40, source_tree='b'*40, binary_sha256='c'*64,
                compiler='synthetic fixture, no compiler executed', std_revision='d'*40,
                actual_measurement='none: synthetic unit fixture',
                functions={name: dict(report=dict(status='present', wir_size=1, blocks=1, cluster_members=[name]),
                                      machine=dict(status='present', frame_bytes=16, calls=[], tails=[]))
                           for name in contract.NAMES},
                depths={name: dict(stack_kib=8192, cap=60000, completes=100, fails=101, censored=False)
                        for name in contract.SHAPES},
                artifacts={name: 'e'*64 for name in ('codegen-report.txt', 'disassembly.txt', 'probes.jsonl')})


def log(data):
    return ('RELEASE-DIAGNOSTIC-BEGIN fixture=synthetic-no-measurement\n' +
            ''.join('FRAME name='+n+' fixture=1\n' for n in contract.NAMES) +
            ''.join('DEPTH shape='+n+' fixture=1\n' for n in contract.SHAPES) +
            'RELEASE-DIAGNOSTIC-JSON '+json.dumps(data)+'\n' +
            'RELEASE-DIAGNOSTIC-END status=measured functions=14 depths=5\n')


class Diagnostic(unittest.TestCase):
    def test_actual_workflow_has_non_gating_loud_steps(self):
        contract.workflow((ROOT/'.github/workflows/ci.yml').read_text())

    def test_silent_output_is_rejected(self):
        with self.assertRaises(AssertionError):
            contract.emission('')

    def test_header_only_is_rejected(self):
        with self.assertRaises(AssertionError):
            contract.emission('RELEASE-DIAGNOSTIC-BEGIN fixture=1\n')

    def test_complete_synthetic_table_is_readable(self):
        self.assertEqual(contract.emission(log(fixture()))['actual_measurement'], 'none: synthetic unit fixture')

    def test_unmeasured_is_not_a_cost_claim(self):
        d = fixture();d['status'] = 'unmeasured'
        with self.assertRaises(AssertionError):
            contract.emission(log(d))

    def test_missing_function_rejected(self):
        d = fixture();del d['functions']['ar_err']
        with self.assertRaises(AssertionError):
            contract.payload(d)

    def test_absence_is_explicit_not_empty_calls(self):
        d = fixture();d['functions']['ar_err']['machine'] = {'status': 'no separate Mach-O symbol'}
        contract.payload(d)
        d['functions']['ar_err']['machine']['calls'] = []
        with self.assertRaises(AssertionError):
            contract.payload(d)

    def test_cap_is_a_lower_bound_not_exact(self):
        d = fixture();d['depths']['func'].update(completes=60000, fails=None, censored=True)
        contract.payload(d)
        d['depths']['func']['fails'] = 60001
        with self.assertRaises(AssertionError):
            contract.payload(d)

    def test_lower_failure_does_not_make_a_bracket(self):
        d = fixture();d['depths']['func']['fails'] = 99
        with self.assertRaises(AssertionError):
            contract.payload(d)

    def test_cluster_membership_is_symmetric(self):
        d = fixture();d['functions']['arith']['report']['cluster_members'] = ['arith', 'primary']
        with self.assertRaises(AssertionError):
            contract.payload(d)

    def test_wrong_stack_rejected(self):
        d = fixture();d['depths']['func']['stack_kib'] = 4096
        with self.assertRaises(AssertionError):
            contract.payload(d)

    def test_missing_raw_artifact_rejected(self):
        d = fixture();del d['artifacts']['probes.jsonl']
        with self.assertRaises(AssertionError):
            contract.payload(d)

    def test_frame_rows_cannot_be_silent(self):
        with self.assertRaises(AssertionError):
            contract.emission(log(fixture()).replace('FRAME name=primary fixture=1\n', ''))


if __name__ == '__main__':
    unittest.main(verbosity=2)
