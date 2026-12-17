"""Compare bounded public script invocations, not their entire projects.

An observation is one fresh container's run of one arm: its exit status (or
the signal that ended it), its standard output and error as raw bytes, and
the final files, directories and symbolic links under every writable mount.
Nothing is normalised: two observations agree only when every byte, mode
and path agrees. The one declared exception is den's gate-record directory,
target/runs/gate-record.XXXXXX, whose random suffix is kept in the record
and compared as a single slot (its count and mode), never by name.

A row's two Bash observations must agree with each other and reach the
row's stated witness before pelt runs at all; otherwise the row is
reported unstable or blocked, never as a match.
"""
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
INVENTORY_SHA256 = 'db04e23bf88cfd40767047f184c12fff176bd34b80bbba94f2f18b201f3dc8e3'
CASES = '018 013 015 041 045 065 150 064 151 119 128 332 007 012 161 257 259 261 kernel-out'.split()
KINDS = ['positive'] * 9 + ['fixture'] * 2 + ['positive'] + ['challenge'] * 7
# Rows run with empty /out/build and /out/cache, as PAX_BUILD and PAX_CACHE.
PAX_DIRS = ('161', '257', '259', '261', 'kernel-out')
# build-kernel past its usage check: PAX_ROOT comes from BASH_SOURCE in
# tools/lib.sh, and kernel/kmain.lu is not staged, so the source test fails
# before any directory is made.
KERNEL_OUT_ERR = b'build-kernel: no source: /repo/kernel/kmain.lu\n'
REPOS = {'wolffe-lang/' + name for name in ('wolf-interp', 'wolf-lang', 'pax', 'den')}
TEMPORARY = re.compile(r'target/runs/gate-record[.][0-9A-Za-z]{6}')
ARM_ERRORS = ('timeout', 'truncated', 'descriptor-leak', 'survivors')
PREFLIGHT_OUT = b'preflight ok\n'
PREFLIGHT_FILE = {'out/x': {'mode': '0644', 'hex': b'bytes\n'.hex()}}


def require(ok, why):
    if not ok:
        raise ValueError(why)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load():
    source = HERE / 'inventory.json'
    require(sha(source) == INVENTORY_SHA256, 'inventory digest')
    spec = json.loads(source.read_text())
    require(set(spec['revisions']) == set(spec['blobs']) == set(spec['modes']) == REPOS, 'repository set')
    require([c['id'] for c in spec['cases']] == CASES, 'entry set')
    require([c['kind'] for c in spec['cases']] == KINDS, 'entry classes')
    require(len(set(spec['test_names'])) == len(spec['test_names']) == 126, 'test name count')
    require(len(set(spec['leaves'])) == len(spec['leaves']) == 53, 'plan size')
    require(set(spec['nested']) == set(CASES), 'reviewed helper lists')
    require('kernel/kmain.lu' not in spec['blobs']['wolffe-lang/pax'], 'kernel-out needs kernel/kmain.lu unstaged')
    for repo, files in spec['blobs'].items():
        require(re.fullmatch('[0-9a-f]{40}', spec['revisions'][repo]), 'revision')
        require(set(files) == set(spec['modes'][repo]), 'mode for every file')
        for path, oid in files.items():
            require(re.fullmatch('[0-9a-f]{40}', oid) and not path.startswith('/') and '..' not in path.split('/'), 'input path')
    for row in spec['cases']:
        require(row['argv'][0] in spec['blobs'][row['repo']], 'unknown entry')
    return spec


def split_effects(key, raw):
    """Move den's one declared random directory into its slot; keep its raw name."""
    dirs = dict(raw['dirs'])
    temporary = []
    if key == '332':
        for path in sorted(dirs):
            if TEMPORARY.fullmatch(path):
                temporary.append({'path': path, 'mode': dirs.pop(path)})
    return dict(raw, dirs=dirs, temporary_dirs=temporary)


def effects(value):
    # The dry plan intentionally leaves one empty mktemp directory. Its
    # raw name is retained in the record; it never names a file.
    return (value['files'], value['dirs'], sorted(t['mode'] for t in value['temporary_dirs']))


def equal(left, right):
    return all(left[k] == right[k] for k in ('code', 'signal', 'out', 'err')) and effects(left) == effects(right)


def valid_effects(key, value):
    dirs = ['out/build', 'out/cache'] if key in PAX_DIRS else []
    if key == '332':
        dirs = ['target/runs', 'target/tmp']
    require(value['dirs'] == {path: '0755' for path in dirs}, 'unexpected retained directories')
    temp = value['temporary_dirs']
    require(len(temp) == int(key == '332') and all(TEMPORARY.fullmatch(t['path']) and t['mode'] == '0755' for t in temp),
            'unexpected temporary directory')
    expected = {'out/start.o': {'mode': '0644', 'hex': b'not an object\n'.hex()}} if key == '045' else {}
    if key == 'preflight':
        expected = PREFLIGHT_FILE
    require(value['files'] == expected, 'unexpected file effects')


def witness(key, value, proof):
    valid_effects(key, value)
    if key == 'kernel-out':
        require(value['code'] == 2 and value['signal'] is None, 'reference status')
        require(value['out'] == '' and bytes.fromhex(value['err']) == KERNEL_OUT_ERR, 'source path from PAX_ROOT')
        return
    require(value['code'] == 0 and value['signal'] is None, 'reference status')
    out, err = bytes.fromhex(value['out']), bytes.fromhex(value['err'])
    lines = out.decode('utf-8').splitlines()
    require(err == (b'NOT-RUN ssh-interop: needs both DEN_SSH_HOST (unset) and DEN_SSH_PEER_ROOT (unset)\n' if key == '332' else b''), 'reference diagnostics')
    if key == 'preflight':
        require(out == PREFLIGHT_OUT, 'preflight output')
    elif key == '018':
        require(lines == proof['plan'], 'partition')
    elif key == '013':
        require(lines[0].startswith('host libc: ') and 'highest GLIBC symbol version needed:' in lines[1] and lines[-1].endswith('<= GLIBC_2.99'), 'ELF floor')
    elif key == '015':
        require('ELF Header:' in lines and 'There is no dynamic section in this file.' in lines and lines[-1] == 'sha256 ' + proof['static'] + '  /fixtures/static-exec', 'static ELF')
    elif key == '041':
        require(len(lines) == 26 and all(x.startswith('ok   ') for x in lines), 'serial checks')
    elif key == '045':
        require(not out, 'unexpected assembler output')
    elif key in ('065', '150'):
        title = 'screen' if key == '065' else 'console'
        require(lines[0] == 'PAX: the ' + title and lines[-1] == 'marker' and b'discard' not in out and len(lines) == 3, 'filter result')
    elif key in ('064', '151'):
        require(lines == proof[key], 'named fixture pairs')
    elif key == '119':
        require(out == b'<two words>\n<>\n<tail>\n', 'argument boundaries')
    elif key == '128':
        require(out == b'late:a b\n', 'stream replay')
    elif key == '332':
        leaves = [json.loads(x) for x in lines]
        require([leaf['name'] for leaf in leaves] == proof['leaves'] and all(leaf['argv'] and leaf['inputs'] for leaf in leaves), 'dry plan')
    elif key == '007':
        require(out == b'270 240 210\n', 'arithmetic')
    elif key == '012':
        require(b'planted hole' in out and b'planted double' in out and lines[-1] == 'self-test: the clean set is green and both plants are red.', 'shard controls')
    elif key in ('161', '257', '259', '261'):
        require(out and hashlib.sha256(out).hexdigest() == proof[key], 'help bytes')
    else:
        raise ValueError('unknown witness')


def shape(observation):
    """An observation the supervisor could not complete is an infrastructure failure."""
    require(set(observation) >= {'code', 'signal', 'out', 'err', 'files', 'dirs', 'temporary_dirs', 'error'}, 'observation fields')
    require(observation['error'] in (None,) + ARM_ERRORS, 'supervisor error: %s' % observation['error'])
    if observation['error'] is None:
        require((observation['code'] is None) != (observation['signal'] is None), 'status or signal')
        require(observation['code'] is None or observation['code'] in range(256), 'status range')


def classify(key, observations, proof):
    """Return the row's verdict; raise ValueError on an infrastructure or count failure."""
    require(len(observations) in (2, 4), 'observation count')
    for observation in observations:
        shape(observation)
    bash = observations[:2]
    failed = [o['error'] for o in bash if o['error']]
    if failed:
        return 'blocked-bash-' + failed[0]
    if not equal(*bash):
        return 'unstable-bash'
    try:
        witness(key, bash[0], proof)
    except (ValueError, KeyError, IndexError, UnicodeDecodeError) as error:
        return 'blocked-bash-witness: %s' % error
    if len(observations) == 2:
        return 'ready'
    pelt = observations[2:]
    if any(o['error'] == 'timeout' for o in pelt):
        return 'timed-out'
    failed = [o['error'] for o in pelt if o['error']]
    if failed:
        return 'rejected-pelt-' + failed[0]
    if not equal(*pelt):
        return 'unstable-pelt'
    return 'identical' if equal(bash[0], pelt[0]) else 'different'


def observation(**changes):
    data = dict(code=0, signal=None, out=PREFLIGHT_OUT.hex(), err='', files=PREFLIGHT_FILE, dirs={},
                temporary_dirs=[], error=None)
    data.update(changes)
    return data


def selfcheck():
    load()
    good = observation()
    require(classify('preflight', [good] * 2, {}) == 'ready', 'ready sample')
    require(classify('preflight', [good] * 4, {}) == 'identical', 'good sample')
    changes = [('out', '01'), ('err', '01'), ('code', 1), ('code', None), ('signal', 9),
               ('files', {'extra': {}}), ('files', {'out/x': {'mode': '0600', 'hex': b'bytes\n'.hex()}}),
               ('files', {'out/x': {'mode': '0644', 'hex': b'bytez\n'.hex()}}), ('dirs', {'extra': '0755'}),
               ('temporary_dirs', [{'path': 'target/runs/gate-record.abcdef', 'mode': '0755'}])]
    for field, value in changes:
        diff = dict(good, **{field: value})
        if field == 'code' and value is None:
            diff['signal'] = 6
        if field == 'signal':
            diff['code'] = None
        require(classify('preflight', [good, good, diff, diff], {}) == 'different', field)
        require(classify('preflight', [good, diff], {}) == 'unstable-bash', field)
        require(classify('preflight', [good, good, diff, good], {}) == 'unstable-pelt', field)
        require(classify('preflight', [diff, diff], {}).startswith('blocked-bash-witness'), field)
    for error in ARM_ERRORS:
        bad = dict(good, error=error)
        require(classify('preflight', [good, bad], {}) == 'blocked-bash-' + error, error)
        verdict = classify('preflight', [good, good, good, bad], {})
        require(verdict == ('timed-out' if error == 'timeout' else 'rejected-pelt-' + error), error)
    # Two slot directories with different random names are one slot each.
    a = split_effects('332', dict(good, dirs={'target/runs/gate-record.AAAAAA': '0755', 'target/tmp': '0755'}))
    b = split_effects('332', dict(good, dirs={'target/runs/gate-record.BBBBBB': '0755', 'target/tmp': '0755'}))
    c = split_effects('332', dict(good, dirs={'target/runs/gate-record.CCCCCC': '0700', 'target/tmp': '0755'}))
    require(equal(a, b) and not equal(a, c) and a['temporary_dirs'][0]['path'].endswith('AAAAAA'), 'temporary slot')
    require(split_effects('045', dict(good, dirs={'target/runs/gate-record.AAAAAA': '0755'}))['dirs'], 'slot only for 332')
    for broken in [[good], [good] * 3, [dict(good, error='supervisor')] * 2, [dict(good, code=300)] * 2,
                   [dict(good, signal=9)] * 2, [{k: v for k, v in good.items() if k != 'files'}] * 2]:
        try:
            classify('preflight', broken, {})
        except ValueError:
            continue
        raise ValueError('bad control passed')
    # kernel-out: status 2 and one exact diagnostic, with the two empty directories.
    ko = observation(code=2, out='', err=KERNEL_OUT_ERR.hex(), files={}, dirs={'out/build': '0755', 'out/cache': '0755'})
    require(classify('kernel-out', [ko] * 2, {}) == 'ready', 'kernel-out reference')
    require(classify('kernel-out', [ko] * 4, {}) == 'identical', 'kernel-out match')
    root = dict(ko, err=b'build-kernel: no source: //kernel/kmain.lu\n'.hex())
    require(classify('kernel-out', [ko, ko, root, root], {}) == 'different', 'kernel-out root')
    for bad in (root, dict(ko, code=0), dict(ko, out='0a'), dict(ko, dirs={'out/build': '0755'}),
                dict(ko, files={'kernel-out': {'mode': '0644', 'hex': ''}})):
        require(classify('kernel-out', [bad] * 2, {}).startswith('blocked-bash-witness'), 'kernel-out witness')
    print('PASS observer controls and exact %d-entry inventory' % len(CASES))


if __name__ == '__main__':
    selfcheck()
