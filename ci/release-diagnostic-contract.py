#!/usr/bin/env python3
"""The diagnostic is evidence only; empty or partial output is not a table."""
import json
import re

NAMES = ('arith', 'assign_expr', 'cond_expr', 'binary', 'unary', 'primary',
         'ar_peek', 'ar_scan', 'ws', 'ar_err', 'read_name', 'var_value',
         'binop', 'parse_const')
SHAPES = ('func', 'eval', 'dot', 'parens', 'elsechain')
SELECT = "runner.os == 'macOS' && matrix.tier == 'release' && github.event_name == 'workflow_dispatch' && inputs.tier == 'all'"


def payload(data):
    assert data['schema'] == 'pelt-release-diagnostic-v1'
    assert data['status'] == 'measured' and data['architecture'] == 'arm64'
    for key in ('source_head', 'source_tree'):
        assert re.fullmatch('[0-9a-f]{40}', data[key]), key
    assert re.fullmatch('[0-9a-f]{64}', data['binary_sha256'])
    assert data['compiler'] and data['std_revision']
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
    blocks = gauntlet.split('      - ')
    selected = {}
    for block in blocks[1:]:
        for name in ('clock', 'table', 'upload'):
            if '        id: release_diag_' + name + '\n' in block:
                assert name not in selected, 'duplicate diagnostic step'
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
    return selected
