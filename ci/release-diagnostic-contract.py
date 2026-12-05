#!/usr/bin/env python3
"""The diagnostic is evidence only; empty or partial output is not a table."""
import json
import re

NAMES = ('arith', 'assign_expr', 'cond_expr', 'binary', 'unary', 'primary',
         'ar_peek', 'ar_scan', 'ws', 'ar_err', 'read_name', 'var_value',
         'binop', 'parse_const')
SHAPES = ('func', 'eval', 'dot', 'parens', 'elsechain')
SELECT = "runner.os == 'macOS' && matrix.tier == 'release' && github.event_name == 'workflow_dispatch' && inputs.tier == 'all'"
STEPS = {
    'clock': '''      - name: release diagnostic budget clock
        id: release_diag_clock
        if: ${{ @SELECT@ }}
        continue-on-error: true
        timeout-minutes: 1
        run: date +%s > "$RUNNER_TEMP/release-diagnostic.started"
''',
    'table': '''      - name: release arrangement, frames and depth (diagnostic only)
        id: release_diag_table
        if: ${{ always() && !cancelled() && @SELECT@ }}
        continue-on-error: true
        timeout-minutes: 3
        run: |
          set +e
          python3 -I tools/release-cost-diagnostic --output target/release-diagnostic >"$RUNNER_TEMP/release-diagnostic.log" 2>&1
          rc=$?
          set -e
          cat "$RUNNER_TEMP/release-diagnostic.log"
          mkdir -p target/release-diagnostic
          cp "$RUNNER_TEMP/release-diagnostic.log" target/release-diagnostic/diagnostic.log
          if [ "$rc" -ne 0 ]; then exit "$rc"; fi
          python3 -I tools/release-cost-diagnostic --validate-log target/release-diagnostic/diagnostic.log
''',
    'upload': '''      - name: retain release diagnostic evidence (not a gate)
        id: release_diag_upload
        if: ${{ always() && !cancelled() && steps.release_diag_table.outputs.upload == 'true' && @SELECT@ }}
        continue-on-error: true
        timeout-minutes: 1
        uses: actions/upload-artifact@v4
        with:
          name: release-diagnostic-${{ github.sha }}-${{ github.run_attempt }}
          path: target/release-diagnostic
          if-no-files-found: error
          retention-days: 14
''',
}
STEPS = {name: text.replace('@SELECT@', SELECT) for name, text in STEPS.items()}


def without_steps(text):
    """Only these exact non-gating insertions are outside the old gate body."""
    for step in STEPS.values():
        assert text.count(step) <= 1, 'duplicate diagnostic step'
        text = text.replace(step, '')
    return text


def payload(data):
    assert data['schema'] == 'pelt-release-diagnostic-v1'
    assert data['status'] == 'measured' and data['architecture'] == 'arm64'
    for key in ('source_head', 'source_tree'):
        assert re.fullmatch('[0-9a-f]{40}', data[key]), key
    for key in ('binary_sha256', 'compiler_sha256', 'lupin_sha256', 'toolchain_sha256'):
        assert re.fullmatch('[0-9a-f]{64}', data[key]), key
    assert data['compiler'] and data['lupin'] and data['std_revision']
    assert set(data['functions']) == set(NAMES)
    for name, row in data['functions'].items():
        report, machine = row['report'], row['machine']
        assert report['status'] in ('present', 'absent')
        if report['status'] == 'present':
            assert type(report['wir_size']) is int and report['wir_size'] >= 0
            assert type(report['blocks']) is int and report['blocks'] >= 0
            group = report['cluster_members']
            assert group == sorted(set(group)) and name in group
            assert set(group) <= set(NAMES)
            for member in group:
                assert data['functions'][member]['report']['cluster_members'] == group
        assert machine['status'] in ('present', 'no separate Mach-O symbol')
        if machine['status'] == 'present':
            assert type(machine['frame_bytes']) is int
            assert machine['frame_bytes'] >= 0 and machine['frame_bytes'] % 16 == 0
            for kind in ('calls', 'tails'):
                assert machine[kind] == sorted(set(machine[kind]))
                assert all(isinstance(x, str) and x for x in machine[kind])
        else:
            assert 'frame_bytes' not in machine and 'calls' not in machine and 'tails' not in machine
    assert set(data['depths']) == set(SHAPES)
    for row in data['depths'].values():
        assert row['stack_kib'] == 8192 and row['cap'] == 60000
        assert type(row['completes']) is int and 1 <= row['completes'] <= row['cap']
        assert type(row['censored']) is bool
        if row['censored']:
            assert row['completes'] == row['cap'] and row['fails'] is None
        else:
            assert type(row['fails']) is int and row['completes'] < row['fails'] <= row['cap']
            assert row['fails'] - row['completes'] <= max(1, row['completes'] // 100)
    assert set(data['artifacts']) == {'codegen-report.txt', 'disassembly.txt', 'probes.jsonl'}
    assert all(re.fullmatch('[0-9a-f]{64}', x) for x in data['artifacts'].values())
    return data


def emission(text):
    assert text.startswith('RELEASE-DIAGNOSTIC-BEGIN '), 'missing diagnostic header'
    rows = re.findall(r'^RELEASE-DIAGNOSTIC-JSON (.+)$', text, re.M)
    assert len(rows) == 1, 'missing/duplicate diagnostic table'
    data = payload(json.loads(rows[0]))
    assert re.findall(r'^FRAME name=(\S+) ', text, re.M) == list(NAMES)
    assert re.findall(r'^DEPTH shape=(\S+) ', text, re.M) == list(SHAPES)
    assert text.rstrip().endswith('RELEASE-DIAGNOSTIC-END status=measured functions=14 depths=5')
    return data


def workflow(text):
    jobs = dict(re.findall(r'^  ([A-Za-z0-9_-]+):\n(.*?)(?=^  [A-Za-z0-9_-]+:\n|\Z)', text.split('\njobs:\n', 1)[1], re.M | re.S))
    assert list(jobs) == ['plan', 'gauntlet', 'sessions', 'tier', 'nightly-red'], 'changed job set'
    gauntlet = jobs['gauntlet']
    blocks = re.findall(r'^      - (.*?)(?=^      - |^  #|\Z)', gauntlet, re.M | re.S)
    selected = {}
    for block in blocks:
        for name in ('clock', 'table', 'upload'):
            if '        id: release_diag_' + name + '\n' in block:
                assert name not in selected, 'duplicate diagnostic step'
                assert block.rstrip() == STEPS[name].removeprefix('      - ').rstrip(), 'changed diagnostic-only step'
                selected[name] = block
    assert set(selected) == {'clock', 'table', 'upload'}, 'missing release diagnostic step'
    for name, block in selected.items():
        assert '        continue-on-error: true\n' in block, 'diagnostic must not gate'
        assert SELECT in block, 'wrong diagnostic selection'
        if name != 'clock':
            assert 'always() && !cancelled()' in block, 'red builds must still report'
    assert '        timeout-minutes: 3\n' in selected['table']
    assert 'tools/release-cost-diagnostic' in selected['table'], 'missing loud diagnostic command'
    assert 'uses: actions/upload-artifact@v4\n' in selected['upload']
    assert 'path: target/release-diagnostic\n' in selected['upload']
    assert '        timeout-minutes: 1\n' in selected['upload']
    assert gauntlet.index('id: release_diag_clock') < gauntlet.index('uses: actions/checkout@v4')
    assert gauntlet.index('id: release_diag_table') > gauntlet.index('run: tools/reap-witness')
    assert gauntlet.index('id: release_diag_upload') > gauntlet.index('id: release_diag_table')
    return selected
