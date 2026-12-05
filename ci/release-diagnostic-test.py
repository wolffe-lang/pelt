#!/usr/bin/env python3
"""Diagnostic wiring/emission controls, not a substitute for hosted measurements."""
import contextlib
import importlib.machinery
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('release_contract', Path(__file__).with_name('release-diagnostic-contract.py'))
contract = importlib.util.module_from_spec(spec)
spec.loader.exec_module(contract)


def fixture():
    return dict(schema='pelt-release-diagnostic-v1', status='measured', architecture='arm64',
                source_head='a'*40, source_tree='b'*40, binary_sha256='c'*64,
                compiler_sha256='f'*64, lupin_sha256='f'*64, toolchain_sha256='f'*64,
                compiler='synthetic fixture, no compiler executed', lupin='synthetic fixture', std_revision='d'*40,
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

    def tool(self):
        loader = importlib.machinery.SourceFileLoader('release_diagnostic', str(ROOT/'tools/release-cost-diagnostic'))
        spec = importlib.util.spec_from_loader(loader.name, loader)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_empty_disassembly_is_not_fourteen_absences(self):
        with self.assertRaises(ValueError):
            self.tool().assembly('')

    def test_arm_frame_calls_tails_and_explicit_absences(self):
        text = ('_Wsh.primary$aaaa:\n'
                '0000000100000000 stp x29, x30, [sp, #-16]!\n'
                '0000000100000004 sub sp, sp, #0x20\n'
                '0000000100000008 bl 0x100000000\n'
                '000000010000000c bl 0x100000100\n'
                '0000000100000010 b 0x100000100\n'
                '0000000100000014 blr x8\n'
                '_Wsh.unary$bbbb:\n'
                '0000000100000100 ret\n')
        rows = self.tool().assembly(text)
        self.assertEqual(rows['primary']['frame_bytes'], 48)
        self.assertEqual(rows['primary']['calls'], ['Wsh.primary', 'Wsh.unary', 'indirect:x8'])
        self.assertEqual(rows['primary']['tails'], ['Wsh.unary'])
        self.assertEqual(rows['unary']['frame_bytes'], 0)
        self.assertEqual(rows['ar_err'], {'status': 'no separate Mach-O symbol'})

    def test_runtime_instantiations_and_aliases_do_not_merge_evaluator_bodies(self):
        text = ('_runtime$aaaa:\n0000000100000000 ret\n'
                '_runtime$bbbb:\n0000000100000004 ret\n'
                '_runtime$bbbb:\n0000000100000008 ret\n'
                '_Wsh.primary:\n0000000100000100 bl 0x100000008\n')
        self.assertEqual(self.tool().assembly(text)['primary']['calls'], ['runtime'])

    def test_duplicate_evaluator_instantiations_reject(self):
        with self.assertRaises(ValueError):
            self.tool().assembly('_Wsh.primary$aaaa:\n0000000100000000 ret\n_Wsh.primary$bbbb:\n0000000100000004 ret\n')

    def test_arm_register_frame_constant(self):
        text = ('_Wsh.primary:\n0000000100000000 mov x16, #0x20\n'
                '0000000100000004 sub sp, sp, x16\n')
        self.assertEqual(self.tool().assembly(text)['primary']['frame_bytes'], 32)

    def test_unknown_arm_frame_constant_rejects(self):
        with self.assertRaises(ValueError):
            self.tool().assembly('_Wsh.primary:\n0000000100000000 sub sp, sp, x16\n')

    def test_unknown_direct_call_is_not_empty_call_set(self):
        with self.assertRaises(ValueError):
            self.tool().assembly('_Wsh.primary:\n0000000100000000 bl 0x123456789\n')

    def test_duplicate_machine_symbol_rejects(self):
        with self.assertRaises(ValueError):
            self.tool().assembly('_Wsh.primary:\n0000000100000000 ret\n_Wsh.primary:\n0000000100000004 ret\n')

    def test_cluster_labels_can_rename(self):
        report = ('wolf codegen-report\nfn sh.primary home=x size=7 blocks=3 detail=x\n'
                  'fn sh.unary home=x size=5 blocks=2 detail=x\n'
                  'cluster c00 size=12 key=x members=[sh.primary,sh.unary]\n')
        tool = self.tool()
        a = tool.arrangement(report)
        self.assertEqual(a, tool.arrangement(report.replace('c00', 'c89')))
        self.assertEqual(a['primary']['cluster_members'], ['primary', 'unary'])
        self.assertEqual(a['ar_err'], {'status': 'absent'})

    def test_empty_report_is_not_fourteen_absences(self):
        with self.assertRaises(ValueError):
            self.tool().arrangement('wolf codegen-report\n')

    def test_unread_cluster_member_rejects(self):
        with self.assertRaises(ValueError):
            self.tool().arrangement('wolf codegen-report\nfn sh.primary home=x size=7 blocks=3 x\n')

    def test_depth_records_completing_and_failing_bounds(self):
        tool = self.tool();run = object.__new__(tool.Run)
        run.probe = lambda binary, shape, n: n <= 100
        self.assertEqual(run.depth(None, 'func'), dict(stack_kib=8192, cap=60000, completes=100, fails=101, censored=False))

    def test_capped_depth_is_not_exact(self):
        tool = self.tool();run = object.__new__(tool.Run)
        run.probe = lambda binary, shape, n: True
        self.assertEqual(run.depth(None, 'func'), dict(stack_kib=8192, cap=60000, completes=60000, fails=None, censored=True))

    def test_small_valid_failure_is_unmeasured(self):
        tool = self.tool();run = object.__new__(tool.Run)
        run.probe = lambda binary, shape, n: False
        with self.assertRaises(ValueError):
            run.depth(None, 'func')

    def test_rendered_table_is_loud_and_complete(self):
        self.assertEqual(contract.emission(self.tool().render(fixture()))['actual_measurement'], 'none: synthetic unit fixture')

    def test_cli_validator_accepts_fixture_rejects_silence(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('RUNNER_TEMP') or os.environ.get('TMPDIR')) as temporary:
            path = Path(temporary)/'diagnostic.log'
            for text, expected in ((log(fixture()), 0), ('', 1)):
                path.write_text(text)
                result = subprocess.run([sys.executable, '-I', str(ROOT/'tools/release-cost-diagnostic'), '--validate-log', str(path)], capture_output=True, text=True)
                self.assertEqual(result.returncode, expected, result.stderr)

    def test_actual_measurement_refuses_local_execution(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('RUNNER_TEMP') or os.environ.get('TMPDIR')) as temporary:
            out = Path(temporary)/'out'
            with mock.patch.dict(os.environ, {'GITHUB_ACTIONS': 'false'}), contextlib.redirect_stdout(io.StringIO()):
                code = self.tool().measure(out)
            self.assertEqual(code, 75)
            self.assertEqual(json.loads((out/'unmeasured.json').read_text())['status'], 'unmeasured')
            self.assertFalse((out/'pelt-release').exists())

    def fake_pipeline(self, temporary, dirty=False, build_exit=0, silent=False):
        # No compiler, shell under test or disassembler is executed by this test.
        tool = self.tool();base = Path(temporary);out = base/'out'
        for name in ('wolf', 'lupin'):
            (base/name).write_text('synthetic file, not executable\n')
        (base/'STD-REV').write_text('d'*40+'\n')
        (base/'release-diagnostic.started').write_text(str(int(tool.time.time()))+'\n')
        builds = []
        class FakeRun(tool.Run):
            def __init__(self, output):
                self.out = output
                self.env = dict(os.environ, HOME=str(output/'home'), SHELL='/bin/sh')
            def checked(self, argv, **kwargs):
                if argv[0] == 'sh':
                    return ('\n'.join(str(base/name) for name in ('wolf', 'lupin'))+'\n'+str(base)+'\n').encode()
                if argv[0] == 'git':
                    self_env = kwargs['env']
                    assert self_env['HOME'] == os.environ['HOME']
                    return (b' M src/sh/arith.lu\n' if dirty else b'') if argv[1] == 'status' else (('a' if argv[-1] == 'HEAD' else 'b')*40+'\n').encode()
                if argv[0] == 'otool':
                    return b'_Wsh.primary:\n0000000100000000 sub sp, sp, #0x20\n0000000100000004 ret\n'
                return b'synthetic tool identity, no actual compiler execution\n'
            def process(self, argv, **kwargs):
                builds.append(argv)
                assert argv[1:5] == ['build', '--release', '--deny-warnings', '--codegen-report']
                Path(argv[-1]).write_bytes(b'synthetic binary, not executable')
                return build_exit, b'synthetic build stdout\n', b'wolf codegen-report\nfn sh.primary home=x size=7 blocks=3 fixture=1\ncluster c00 size=7 key=x members=[sh.primary]\n'
            def probe(self, binary, shape, n):
                with (self.out/'probes.jsonl').open('a') as stream:
                    stream.write(json.dumps(dict(synthetic=True, shape=shape, n=n))+'\n')
                return n <= 100
        patches = [mock.patch.object(tool, 'Run', FakeRun),
                   mock.patch.object(tool.platform, 'system', return_value='Darwin'),
                   mock.patch.object(tool.platform, 'machine', return_value='arm64'),
                   mock.patch.dict(os.environ, {'GITHUB_ACTIONS': 'true', 'RUNNER_TEMP': str(base), 'GITHUB_OUTPUT': str(base/'step-output')})]
        if silent:
            patches.append(mock.patch.object(tool, 'render', return_value=''))
        with contextlib.ExitStack() as stack:
            for patch in patches:
                stack.enter_context(patch)
            stdout = stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
            code = tool.measure(out)
        return tool, out, builds, stdout.getvalue(), code

    def test_probe_subprocess_is_isolated_and_hash_bound(self):
        # A Python fixture, not pelt: exercise actual subprocess/rlimit handling.
        with tempfile.TemporaryDirectory(dir=os.environ.get('RUNNER_TEMP') or os.environ.get('TMPDIR')) as temporary:
            tool = self.tool();base = Path(temporary);out = base/'out';out.mkdir()
            binary = base/'fixture'
            binary.write_text('#!'+sys.executable+' -I\nimport json,os,resource\nprint(json.dumps(dict(home=os.environ["HOME"],shell=os.environ["SHELL"],stack=resource.getrlimit(resource.RLIMIT_STACK)[0],rcvars=any(k in os.environ for k in ("ENV","BASH_ENV","ZDOTDIR")))))\nprint("after")\n')
            binary.chmod(0o755)
            run = tool.Run(out)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertTrue(run.probe(binary, 'func', 7))
            value = json.loads((out/'probes/func-7.stdout').read_text().splitlines()[0])
            self.assertTrue(value['home'].startswith(str(out/'scratch')+'/'))
            self.assertEqual(value['shell'], '/bin/sh')
            self.assertEqual(value['stack'], 8192*1024)
            self.assertFalse(value['rcvars'])
            row = json.loads((out/'probes.jsonl').read_text())
            self.assertEqual(row['stdout_sha256'], tool.digest(out/'probes/func-7.stdout'))
            self.assertEqual(list((out/'scratch').iterdir()), [])

    def test_full_collector_integration_is_synthetic_not_a_build(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('RUNNER_TEMP') or os.environ.get('TMPDIR')) as temporary:
            tool, out, builds, text, code = self.fake_pipeline(temporary)
            self.assertEqual(code, 0, text)
            data = contract.emission(text)
            self.assertEqual(len(builds), 1)
            self.assertIn('synthetic', data['compiler'])
            self.assertEqual((Path(temporary)/'step-output').read_text(), 'upload=true\n')
            for name, value in data['artifacts'].items():
                self.assertEqual(tool.digest(out/name), value)
            self.assertEqual(data['functions']['primary']['machine']['frame_bytes'], 32)

    def test_silent_renderer_cannot_write_a_measured_summary(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('RUNNER_TEMP') or os.environ.get('TMPDIR')) as temporary:
            _, out, _, text, code = self.fake_pipeline(temporary, silent=True)
            self.assertEqual(code, 75)
            self.assertIn('UNMEASURED', text)
            self.assertFalse((out/'summary.json').exists())

    def test_dirty_source_refuses_before_any_fake_build(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('RUNNER_TEMP') or os.environ.get('TMPDIR')) as temporary:
            _, out, builds, _, code = self.fake_pipeline(temporary, dirty=True)
            self.assertEqual(code, 75)
            self.assertEqual(builds, [])
            self.assertFalse((out/'summary.json').exists())

    def test_compile_error_is_unmeasured_and_retained(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('RUNNER_TEMP') or os.environ.get('TMPDIR')) as temporary:
            _, out, _, text, code = self.fake_pipeline(temporary, build_exit=2)
            self.assertEqual(code, 75)
            self.assertIn('release build exit=2', text)
            self.assertTrue((out/'codegen-report.txt').exists())
            self.assertFalse((out/'summary.json').exists())

    def test_late_job_never_starts_a_build(self):
        tool = self.tool()
        with tempfile.TemporaryDirectory(dir=os.environ.get('RUNNER_TEMP') or os.environ.get('TMPDIR')) as temporary:
            (Path(temporary)/'release-diagnostic.started').write_text(str(int(tool.time.time())-1801)+'\n')
            with mock.patch.object(tool.platform, 'system', return_value='Darwin'), mock.patch.object(tool.platform, 'machine', return_value='arm64'), mock.patch.object(tool, 'Run') as run, mock.patch.dict(os.environ, {'GITHUB_ACTIONS': 'true', 'RUNNER_TEMP': temporary, 'GITHUB_OUTPUT': str(Path(temporary)/'step-output')}), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(tool.measure(Path(temporary)/'out'), 75)
            run.assert_not_called()
            self.assertFalse((Path(temporary)/'step-output').exists())

    def test_upload_order_and_late_budget_guard(self):
        text = (ROOT/'.github/workflows/ci.yml').read_text()
        swapped = text.replace(contract.STEPS['table']+contract.STEPS['upload'], contract.STEPS['upload']+contract.STEPS['table'])
        with self.assertRaises(AssertionError):
            contract.workflow(swapped)
        self.assertIn("steps.release_diag_table.outputs.upload == 'true'", contract.STEPS['upload'])
        self.assertNotIn('GITHUB_ENV', contract.STEPS['clock'])

    def test_gating_or_missing_upload_is_rejected(self):
        text = (ROOT/'.github/workflows/ci.yml').read_text()
        for bad in (text.replace(contract.STEPS['upload'], ''),
                    text.replace('        continue-on-error: true\n', '        continue-on-error: false\n', 1)):
            with self.assertRaises(AssertionError):
                contract.workflow(bad)

    def test_only_exact_diagnostic_inserts_are_excluded(self):
        text = (ROOT/'.github/workflows/ci.yml').read_text()
        clean = contract.without_steps(text)
        self.assertNotIn('id: release_diag_', clean)
        changed = text.replace('        id: release_diag_table\n', '        id: release_diag_table\n        unsafe: extra\n')
        self.assertIn('unsafe: extra', contract.without_steps(changed))
        with self.assertRaises(AssertionError):
            contract.workflow(changed)


if __name__ == '__main__':
    unittest.main(verbosity=2)
