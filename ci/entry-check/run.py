"""Drive the entry comparison: probe, preflight, Bash twice, then pelt twice.

    python3 -I -B ci/entry-check/run.py selftest
    python3 -I -B ci/entry-check/run.py probe     --image ID --stage DIR --pelt DIR --out DIR
    python3 -I -B ci/entry-check/run.py preflight --image ID --stage DIR --pelt DIR --out DIR
    python3 -I -B ci/entry-check/run.py batch     --image ID --stage DIR --pelt DIR --out DIR

Every arm runs in a fresh rootless container: no network, every capability
dropped, no new privileges, uid 1000, a read-only root and /repo, read-only
fixtures, empty bounded tmpfs scratch with noexec, fixed memory (swap equal),
process, file-size and time limits, one CPU (the same CPU for every arm),
and each program no row may reach covered by an empty, non-executable file.
The isolation is read back from inside (`probe`) before any row runs, and a
parser that accepts any planted mismatch refuses the batch (`preflight`).
`batch` runs each row's Bash arm twice (forward, then in reverse order); a
row whose two Bash runs differ or miss the row's witness is reported, never
compared. Then pelt twice, the same way. Compatibility differences are
results; infrastructure and count failures exit nonzero.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import account  # noqa: E402

MIB = 1024 * 1024
BASE_ENV = {'HOME': '/sandbox/home', 'TMPDIR': '/sandbox/tmp', 'SHELL': '/bin/sh', 'PATH': '/usr/bin:/bin',
            'LC_ALL': 'C', 'TZ': 'UTC', 'PYTHONDONTWRITEBYTECODE': '1'}
SCRATCH = ('/sandbox/home', '/sandbox/tmp', '/out')
PROGRAMS = ('bash', 'python3', 'awk', 'sed', 'grep', 'readelf', 'objdump', 'ldd', 'cmp', 'diff', 'sha256sum',
            'cksum', 'sort', 'cut', 'tr', 'head', 'tail', 'wc', 'mktemp', 'cp', 'mv', 'rm', 'cat', 'printf',
            'env', 'basename', 'dirname', 'comm', 'uniq', 'true', 'sleep', 'chmod', 'mkdir', 'paste', 'id')
BASH_PROBE = ('printf "%s\\n" "$BASH_VERSION"; if shopt -oq posix; then echo posix-on; else echo posix-off; fi; '
              'umask; pwd; id -u; id -G')
WRITE_PROBE = ('for d in / /tmp /var/tmp /run /etc /usr/bin /repo /fixtures /harness /opt/pelt /dev; do '
               'if : 2>/dev/null >"$d/.w"; then echo "writable $d"; rm -f "$d/.w"; else echo "refused $d"; fi; done; '
               'for d in /sandbox/home /sandbox/tmp /out /repo/target; do : >"$d/.w" && rm "$d/.w" && echo "scratch $d"; done; '
               'cc --version >/dev/null 2>&1; echo "masked status $?"')
PLANTS = {
    # script: the verdict the planted candidate must get against good.sh
    'good.sh': 'identical',
    'plant-stdout.sh': 'different',
    'plant-stderr.sh': 'different',
    'plant-status.sh': 'different',
    'plant-mode.sh': 'different',
    'plant-bytes.sh': 'different',
    'plant-extra.sh': 'different',
    'plant-readonly.sh': 'different',
    'plant-timeout.sh': 'timed-out',
    'plant-flood.sh': 'rejected-pelt-truncated',
    'plant-survivor.sh': 'rejected-pelt-survivors',
    'plant-leak.sh': 'rejected-pelt-descriptor-leak',
}


def require(ok, why):
    if not ok:
        raise ValueError(why)


def log(*parts):
    print(*parts, flush=True)


class Engine:
    """Fresh-container runs with one fixed set of isolation flags."""

    def __init__(self, image, stage, pelt, out, spec):
        require(len(image) == 71 and image.startswith('sha256:'), 'image id')
        self.image, self.stage, self.pelt, self.out, self.spec = image, Path(stage), Path(pelt), Path(out), spec
        self.cpu = min(os.sched_getaffinity(0))
        self.cgroup_cpu = True
        self.masks = []
        self.empty = self.out.parent / 'mask-empty'
        self.out.mkdir(parents=True, exist_ok=True)
        if not self.empty.exists():
            self.empty.write_bytes(b'')
            os.chmod(self.empty, 0o644)

    def argv(self, repo, limits, action, spec):
        size = '%dm' % limits['scratch_mib']
        # Podman 4.9's tmpfs options are rw/ro, exec, suid, dev, size, mode,
        # tmpcopyup, noswap (rootful only) and U: no uid or gid, so the
        # scratch is sticky and world-writable, as a /tmp is.
        tmpfs = 'rw,noexec,nosuid,nodev,size=%s,mode=1777' % size
        memory = '%dm' % limits['memory_mib']
        fsize = limits['scratch_mib'] * MIB
        argv = ['taskset', '-c', str(self.cpu), 'podman', 'run', '--rm', '--pull=never', '--init',
                '--network=none', '--read-only', '--read-only-tmpfs=false', '--cap-drop=all',
                '--security-opt=no-new-privileges', '--user=1000:1000', '--hostname=entry-check',
                '--memory=' + memory, '--memory-swap=' + memory, '--pids-limit=%d' % limits['pids'],
                '--ulimit=fsize=%d:%d' % (fsize, fsize), '--timeout=%d' % (limits['timeout_s'] + 30)]
        if self.cgroup_cpu:
            argv.append('--cpus=%d' % limits['cpus'])
        for path in SCRATCH:
            argv += ['--tmpfs', path + ':' + tmpfs]
        if repo == 'den':
            argv += ['--tmpfs', '/repo/target:' + tmpfs]
        argv += ['-v', '%s:/repo:ro' % (self.stage / 'repos' / repo),
                 '-v', '%s:/fixtures:ro' % (self.stage / 'fixtures'),
                 '-v', '%s:/harness:ro' % HERE,
                 '-v', '%s:/opt/pelt:ro' % self.pelt]
        for real in self.masks:
            argv += ['-v', '%s:%s:ro' % (self.empty, real)]
        argv += ['--workdir=/repo', '--entrypoint=/usr/bin/python3', self.image,
                 '-I', '-B', '/harness/supervise.py', action, json.dumps(spec, sort_keys=True)]
        return argv

    def run(self, repo, limits, action, spec):
        argv = self.argv(repo, limits, action, spec)
        started = time.monotonic()
        result = subprocess.run(argv, capture_output=True, timeout=limits['timeout_s'] + 90)
        lines = result.stdout.decode(errors='replace').splitlines()
        if result.returncode or len(lines) != 1:
            raise ValueError('container failed (exit %d): %s' % (result.returncode, result.stderr.decode(errors='replace')[-2000:]))
        record = json.loads(lines[0])
        record['engine_stderr'] = result.stderr.decode(errors='replace')
        record['engine_seconds'] = round(time.monotonic() - started, 3)
        return record


def case_spec(case, arm, limits):
    script, args = case['argv'][0], case['argv'][1:]
    shell = (['/usr/bin/bash', '--noprofile', '--norc', '--'] if arm == 'bash'
             else ['/opt/pelt/pelt', '--bash-subset=bash-core-1', '--'])
    roots = [[p, p[1:]] for p in SCRATCH] + [['/dev/shm', 'dev/shm']]
    if case['repo'] == 'wolffe-lang/den':
        roots.append(['/repo/target', 'target'])
    env = dict(BASE_ENV)
    env.update(case['env'])
    return {'argv': shell + [script] + args, 'env': env, 'cwd': '/repo', 'timeout': limits['timeout_s'],
            'stream_bytes': limits['stream_bytes'], 'roots': roots,
            'dirs': ['/out/build', '/out/cache'] if case['id'] in account.PAX_DIRS else []}


def limits_for(spec, key):
    return spec['limits'].get(key, spec['limits']['default'])


def check_before(record, spec):
    want_dirs = {d[1:]: '0755' for d in spec['dirs']}
    require(record['before'] == {'files': {}, 'dirs': want_dirs}, 'scratch was not empty before the run')


def probe_spec(spec, children):
    limits = spec['limits']['default']
    # den's tree, so that all four scratch mounts (its target/ too) are read back
    base = case_spec({'id': 'probe', 'argv': ['/dev/null'], 'env': {}, 'repo': 'wolffe-lang/den'}, 'bash', limits)
    return dict(base, masked=spec['image']['masked'], packages=sorted(spec['image']['packages']),
                programs=list(PROGRAMS), children=children)


def probe(engine, spec, with_pelt):
    """Read the isolation back from inside; return the list of failed checks."""
    children = [['/usr/bin/env'], ['/usr/bin/bash', '--noprofile', '--norc', '-c', BASH_PROBE],
                ['/usr/bin/bash', '--noprofile', '--norc', '-c', WRITE_PROBE]]
    if with_pelt:
        children.append(['/opt/pelt/pelt', '--bash-subset=bash-core-1', '-c', 'echo pelt-ok'])
    pspec = probe_spec(spec, children)
    limits = spec['limits']['default']

    def attempt():
        try:
            return engine.run('den', limits, 'probe', pspec)
        except ValueError as error:
            if 'cgroup' not in str(error) or not engine.cgroup_cpu:
                raise
            # The runner did not delegate the cpu controller: hold every arm to
            # the same one CPU by affinity alone, and say so in the record.
            log('NOTE cpu controller unavailable; one CPU by affinity only:', str(error)[-300:])
            engine.cgroup_cpu = False
            return engine.run('den', limits, 'probe', pspec)
    if not engine.masks:
        # Discover what to cover, in the same container shape, before covering it.
        found = attempt()
        engine.masks = sorted({m['real'] for m in found['masked_present'].values()})
        require(engine.masks, 'no program to cover was found: the image is not the pinned one')
    report = attempt()
    report['cpu_mode'] = 'cgroup+affinity' if engine.cgroup_cpu else 'affinity'
    report['masks'] = engine.masks
    failures, checked = [], []

    def check(ok, what):
        checked.append(what)
        log(('PASS ' if ok else 'FAIL ') + 'probe ' + what)
        if not ok:
            failures.append(what)
    status = report['status']
    check(report['uid'] == report['euid'] == 1000 and report['gid'] == 1000, 'uid and gid 1000')
    check(report['groups'] in ([], [1000]), 'no supplementary groups')
    check(all(status[k] == '0000000000000000' for k in ('CapInh', 'CapPrm', 'CapEff', 'CapBnd', 'CapAmb')), 'no capabilities')
    check(status['NoNewPrivs'] == '1' and status['Seccomp'] == '2', 'no new privileges, seccomp filter')
    cg = report['cgroup']
    check(cg['memory.max'] == str(limits['memory_mib'] * MIB) and cg['memory.swap.max'] == '0', 'memory and swap cap')
    check(cg['pids.max'] == str(limits['pids']), 'process cap')
    check(not engine.cgroup_cpu or cg['cpu.max'] == '%d 100000' % (limits['cpus'] * 100000), 'cpu quota')
    check(report['affinity'] == [engine.cpu], 'one fixed CPU')
    fsize = limits['scratch_mib'] * MIB
    check(report['rlimits']['RLIMIT_FSIZE'] == [fsize, fsize], 'file-size cap')
    check(report['network'] == 'ENETUNREACH' and report['interfaces'] == ['lo'], 'no network')
    mounts = {m['target']: m for m in report['mounts']}
    for target in ('/', '/repo', '/fixtures', '/harness', '/opt/pelt'):
        check(target in mounts and 'ro' in mounts[target]['options'].split(','), 'read-only ' + target)
    for target in SCRATCH + ('/repo/target',):
        m = mounts.get(target, {'options': '', 'fstype': '', 'super': ''})
        opts, sb = m['options'].split(','), m['super'].split(',')
        root = report['scratch_roots'].get(target, {})
        # The mode comes from stat: tmpfs leaves its default 1777 out of the
        # superblock options. Size and the mount flags come from mountinfo.
        check(m['fstype'] == 'tmpfs' and {'rw', 'noexec', 'nosuid', 'nodev'} <= set(opts)
              and 'size=%dk' % (limits['scratch_mib'] * 1024) in sb
              and root == {'uid': 0, 'gid': 0, 'mode': '1777'}, 'bounded scratch ' + target)
    check(report['packages'] == spec['image']['packages'], 'pinned packages')
    check(report['programs']['bash'] == spec['image']['bash_sha256'], 'pinned bash executable')
    check(all(v['size'] == 0 and not v['executable'] for v in report['masked_present'].values())
          and len(report['masked_present']) >= len(engine.masks), 'covered programs are empty and not executable')
    env_child, bash_child, write_child = report['child'][:3]
    want_env = sorted('%s=%s' % kv for kv in BASE_ENV.items())
    check(env_child['error'] is None and sorted(bytes.fromhex(env_child['out']).decode().splitlines()) == want_env,
          'the arm sees exactly the base environment')
    lines = bytes.fromhex(bash_child['out']).decode().splitlines()
    check(len(lines) == 6 and lines[:5] == [spec['image']['bash_version'], 'posix-off', '0022', '/repo', '1000']
          and lines[5] == '1000', 'bash identity, default mode, umask, cwd, uid, gid')
    lines = bytes.fromhex(write_child['out']).decode().splitlines()
    want = (['refused ' + d for d in ('/', '/tmp', '/var/tmp', '/run', '/etc', '/usr/bin', '/repo', '/fixtures',
                                      '/harness', '/opt/pelt', '/dev')]
            + ['scratch ' + d for d in SCRATCH + ('/repo/target',)] + ['masked status 126'])
    check(lines == want, 'read-only tree, writable scratch, covered compiler refused')
    for child in report['child']:
        check(child['error'] is None and child['before'] == {'files': {}, 'dirs': {}} and not child['files'], 'child left no files')
    if with_pelt:
        pelt_child = report['child'][3]
        check(bytes.fromhex(pelt_child['out']) == b'pelt-ok\n' and pelt_child['code'] == 0, 'pelt starts in the bash subset')
        check(report['pelt'] == hashlib.sha256((engine.pelt / 'pelt').read_bytes()).hexdigest(), 'the built pelt is the one mounted')
    name = 'probe-pelt.json' if with_pelt else 'probe.json'
    (engine.out / name).write_text(json.dumps(report, indent=1, sort_keys=True) + '\n')
    log('END probe%s checks=%d failed=%d' % ('-pelt' if with_pelt else '', len(checked), len(failures)))
    return failures


def preflight(engine, spec):
    """Real containers, pinned Bash in both arms, against planted candidates."""
    limits = dict(spec['limits']['default'])
    results, failures = {}, []

    def observe(script, timeout=None):
        use = dict(limits, timeout_s=timeout or limits['timeout_s'])
        case = {'id': 'preflight', 'argv': [script], 'env': {}, 'repo': 'preflight'}
        cspec = case_spec(case, 'bash', use)
        record = engine.run('preflight', use, 'run', cspec)
        check_before(record, cspec)
        return account.split_effects('preflight', record)
    good = [observe('good.sh'), observe('good.sh')]
    for script, want in PLANTS.items():
        timeout = 3 if script == 'plant-timeout.sh' else None
        planted = [observe(script, timeout), observe(script, timeout)]
        verdict = account.classify('preflight', good + planted, {})
        ok = verdict == want
        if script == 'plant-readonly.sh':
            ok = ok and b'Read-only file system' in bytes.fromhex(planted[0]['err'])
        results[script] = {'verdict': verdict, 'want': want, 'observations': planted}
        log(('PASS' if ok else 'FAIL'), 'preflight', script, verdict)
        if not ok:
            failures.append(script)
    # The reference side: an unstable pair and a missed witness are never matches.
    stdout_plant = results['plant-stdout.sh']['observations'][0]
    for name, pair, want in (('unstable reference', [good[0], stdout_plant], 'unstable-bash'),
                             ('missed witness', [stdout_plant, stdout_plant], 'blocked-bash-witness')):
        verdict = account.classify('preflight', pair, {})
        ok = verdict.startswith(want)
        log(('PASS' if ok else 'FAIL'), 'preflight', name, verdict)
        if not ok:
            failures.append(name)
    # A missing row refuses the account.
    try:
        summarize(spec, {c: {'verdict': 'identical'} for c in account.CASES[1:]})
        failures.append('missing case')
        log('FAIL preflight missing case accepted')
    except ValueError:
        log('PASS preflight missing case refused')
    (engine.out / 'preflight.json').write_text(json.dumps({'good': good, 'plants': results}, indent=1, sort_keys=True) + '\n')
    log('END preflight plants=%d failed=%d' % (len(PLANTS) + 3, len(failures)))
    return failures


def summarize(spec, rows):
    require(sorted(rows) == sorted(account.CASES), 'every planned row, once')
    kinds = {c['id']: c['kind'] for c in spec['cases']}
    table = {}
    for key, row in rows.items():
        table.setdefault(row['verdict'].split(':')[0], []).append(key)
    mixed = sorted(k for k, v in spec['nested'].items() if any('(bash)' in x or 'python3' in x or 'bash script' in x for x in v))
    agree = [k for k in rows if rows[k]['verdict'] == 'identical' and kinds[k] in ('positive', 'fixture')]
    differ = [k for k in rows if rows[k]['verdict'] == 'different' and kinds[k] == 'challenge']
    return {'verdicts': {k: sorted(v) for k, v in sorted(table.items())}, 'kinds': kinds, 'mixed': mixed,
            'positive_or_fixture_identical': sorted(agree), 'challenge_different': sorted(differ)}


def batch(engine, spec, proof):
    obs = {c['id']: {'bash': [None, None], 'pelt': [None, None]} for c in spec['cases']}
    cases = {c['id']: c for c in spec['cases']}
    stream = (engine.out / 'observations.jsonl').open('w')

    def one(key, arm, rep, order):
        case = cases[key]
        limits = limits_for(spec, key)
        cspec = case_spec(case, arm, limits)
        record = engine.run(case['repo'].split('/')[1], limits, 'run', cspec)
        check_before(record, cspec)
        observation = account.split_effects(key, record)
        obs[key][arm][rep] = observation
        stream.write(json.dumps({'case': key, 'arm': arm, 'rep': rep + 1, 'order': order, 'argv': cspec['argv'],
                                 'env': cspec['env'], 'observation': observation}, sort_keys=True) + '\n')
        stream.flush()
        log('RUN %s %s rep=%d status=%s signal=%s error=%s secs=%s' % (key, arm, rep + 1, observation['code'],
            observation['signal'], observation['error'], observation['seconds']))
    order = list(account.CASES)
    for i, key in enumerate(order):
        one(key, 'bash', 0, i)
    for i, key in enumerate(reversed(order)):
        one(key, 'bash', 1, i)
    rows = {}
    for key in order:
        rows[key] = {'verdict': account.classify(key, obs[key]['bash'], proof)}
        log('BASH %s %s' % (key, rows[key]['verdict']))
    ready = [k for k in order if rows[k]['verdict'] == 'ready']
    log('END bash-stage rows=%d observations=%d ready=%d' % (len(order), 2 * len(order), len(ready)))
    for i, key in enumerate(ready):
        one(key, 'pelt', 0, i)
    for i, key in enumerate(reversed(ready)):
        one(key, 'pelt', 1, i)
    for key in order:
        if key in ready:
            rows[key]['verdict'] = account.classify(key, obs[key]['bash'] + obs[key]['pelt'], proof)
        else:
            rows[key]['verdict'] = 'not-run: ' + rows[key]['verdict']
        log('ROW %s %s %s' % (key, cases[key]['kind'], rows[key]['verdict']))
    stream.close()
    summary = summarize(spec, rows)
    summary['rows'] = rows
    summary['observations'] = 2 * len(order) + 2 * len(ready)
    (engine.out / 'summary.json').write_text(json.dumps(summary, indent=1, sort_keys=True) + '\n')
    log('END pelt-stage rows=%d observations=%d' % (len(ready), 2 * len(ready)))
    return summary


def accepted(summary):
    rows = summary['rows']
    return (summary['observations'] == 76 and set(rows) == set(account.CASES)
            and all(row['verdict'] == 'identical' for row in rows.values()))


def selftest():
    # All 19 rows and both repetitions in each arm must pass.
    good = {'observations': 76, 'rows': {key: {'verdict': 'identical'} for key in account.CASES}}
    require(accepted(good), 'acceptance control')
    require(not accepted(dict(good, observations=75)), 'missing observation plant')
    altered = dict(good['rows'], **{'007': {'verdict': 'different'}})
    require(not accepted(dict(good, rows=altered)), 'regex challenge mismatch plant')
    del altered['007']
    require(not accepted(dict(good, rows=altered)), 'omitted script plant')
    account.selfcheck()
    spec = account.load()
    # The container argv carries every isolation flag; drop one and this fails.
    engine = Engine.__new__(Engine)
    engine.image, engine.stage, engine.pelt = 'sha256:' + '0' * 64, Path('/stage'), Path('/pelt')
    engine.cpu, engine.cgroup_cpu, engine.masks, engine.empty = 0, True, ['/usr/bin/gcc'], Path('/e')
    limits = spec['limits']['default']
    argv = engine.argv('den', limits, 'run', case_spec(spec['cases'][11], 'pelt', limits))
    for flag in ('--network=none', '--read-only', '--read-only-tmpfs=false', '--cap-drop=all',
                 '--security-opt=no-new-privileges', '--user=1000:1000', '--memory=512m', '--memory-swap=512m',
                 '--pids-limit=64', '--cpus=1', '--ulimit=fsize=67108864:67108864', '/stage/repos/den:/repo:ro',
                 '/stage/fixtures:/fixtures:ro', '/pelt:/opt/pelt:ro', '/e:/usr/bin/gcc:ro', '--pull=never', '--init'):
        require(flag in argv, 'missing isolation flag ' + flag)
    require(argv[:3] == ['taskset', '-c', '0'] and argv.count('--tmpfs') == 4, 'affinity and scratch mounts')
    # Every option is one Podman 4.9 documents (ubuntu-24.04 ships 4.9.3):
    # its mount-option parser takes no uid= or gid= on a tmpfs.
    tmpfs_options = {'rw', 'noexec', 'nosuid', 'nodev', 'size=64m', 'mode=1777'}
    flags = {'--rm', '--pull=never', '--init', '--network=none', '--read-only', '--read-only-tmpfs=false',
             '--cap-drop=all', '--security-opt=no-new-privileges', '--user=1000:1000', '--hostname=entry-check',
             '--memory=512m', '--memory-swap=512m', '--pids-limit=64', '--ulimit=fsize=67108864:67108864',
             '--timeout=50', '--cpus=1', '--workdir=/repo', '--entrypoint=/usr/bin/python3'}
    require(argv[3:5] == ['podman', 'run'], 'podman run')
    k = 5
    while argv[k] != engine.image:
        if argv[k] in ('--tmpfs', '-v'):
            target, options = argv[k + 1].split(':', 1)[-1].rsplit(':', 1) if argv[k] == '-v' else argv[k + 1].split(':', 1)
            allowed = {'ro'} if argv[k] == '-v' else tmpfs_options
            require(set(options.split(',')) <= allowed and (argv[k] == '-v' or set(options.split(',')) == allowed),
                    'mount options outside the documented set: ' + argv[k + 1])
            k += 2
            continue
        require(argv[k] in flags, 'undocumented or unexpected flag ' + argv[k])
        k += 1
    for name in ('/repo', '/fixtures', '/harness', '/opt/pelt'):
        require(sum(a.endswith(':' + name + ':ro') for a in argv) == 1, 'one read-only mount for ' + name)
    require(not any('docker.sock' in a or '.git' in a or 'HOME' in a for a in argv[:-1]), 'no host secrets')
    cs = case_spec(spec['cases'][0], 'bash', limits)
    require(cs['argv'] == ['/usr/bin/bash', '--noprofile', '--norc', '--', 'ci/test-shards.sh', 'plan'], 'bash argv')
    cs = case_spec(spec['cases'][9], 'pelt', limits)
    require(cs['argv'] == ['/opt/pelt/pelt', '--bash-subset=bash-core-1', '--', 'tests/mpx6-entropy.d/qemu-default',
                           '<%s>\\n', '-cpu', 'model', 'two words', '', 'tail'], 'pelt argv keeps every argument')
    require(cs['env'] == dict(BASE_ENV, PAX_QEMU_REAL='/usr/bin/printf'), 'row environment')
    require(case_spec(spec['cases'][14], 'bash', limits)['dirs'] == ['/out/build', '/out/cache'], 'help rows get empty dirs')
    ko = case_spec(spec['cases'][18], 'pelt', limits)
    require(ko['argv'] == ['/opt/pelt/pelt', '--bash-subset=bash-core-1', '--', 'tools/build-kernel', 'kernel-out']
            and ko['dirs'] == ['/out/build', '/out/cache']
            and ko['env'] == dict(BASE_ENV, PAX_BUILD='/out/build', PAX_CACHE='/out/cache'), 'kernel-out row')
    require(limits_for(spec, '332')['timeout_s'] == 120 and limits_for(spec, '018')['timeout_s'] == 20, 'row limits')
    try:
        summarize(spec, {c: {'verdict': 'identical'} for c in account.CASES[:-1]})
    except ValueError:
        pass
    else:
        raise ValueError('a missing row was accepted')
    require(sorted(p.name for p in (HERE / 'preflight').iterdir()) == sorted(PLANTS), 'one script per plant')
    print('PASS driver controls: isolation flags, argv, environment, limits and plants')


def inputs(spec):
    """The build and the oracle read only files whose git ids are the base's."""
    failures = []
    root = HERE.parent.parent
    for path, oid in sorted(spec['build_inputs'].items()):
        got = subprocess.run(['git', '-C', str(root), 'rev-parse', 'HEAD:' + path], capture_output=True, text=True).stdout.strip()
        ok = got == oid
        log(('PASS' if ok else 'FAIL'), 'input', path, got)
        if not ok:
            failures.append(path)
    containerfile = (root / 'tools/oracle/Containerfile').read_text()
    oracle = json.loads((root / 'tests/bash/ORACLE').read_text())
    packages = (root / 'tools/oracle/packages.sha256').read_text()
    for what, ok in (('image base', 'FROM ' + spec['image']['base'] + '\n' in containerfile),
                     ('bash executable pin', oracle['identity']['executable_sha256'] == spec['image']['bash_sha256']),
                     ('bash version pin', oracle['identity']['version'] == spec['image']['bash_version']),
                     ('bash package pin', oracle['identity']['package_sha256'] + '  https://archive.archlinux.org/packages/b/bash/'
                      + oracle['package_file'] in packages)):
        log(('PASS' if ok else 'FAIL'), 'input', what)
        if not ok:
            failures.append(what)
    log('END inputs checked=%d failed=%d' % (len(spec['build_inputs']) + 4, len(failures)))
    return failures


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase', choices=('selftest', 'inputs', 'probe', 'probe-pelt', 'preflight', 'batch'))
    parser.add_argument('--image')
    parser.add_argument('--stage')
    parser.add_argument('--pelt')
    parser.add_argument('--out')
    args = parser.parse_args(argv)
    if args.phase == 'selftest':
        selftest()
        return 0
    spec = account.load()
    if args.phase == 'inputs':
        return 1 if inputs(spec) else 0
    engine = Engine(args.image, args.stage, args.pelt, args.out, spec)
    state = Path(args.out) / 'engine.json'
    if state.exists():
        saved = json.loads(state.read_text())
        engine.masks, engine.cgroup_cpu = saved['masks'], saved['cgroup_cpu']
    if args.phase in ('probe', 'probe-pelt'):
        failures = probe(engine, spec, args.phase == 'probe-pelt')
        state.write_text(json.dumps({'masks': engine.masks, 'cgroup_cpu': engine.cgroup_cpu}) + '\n')
        return 1 if failures else 0
    require(state.exists(), 'probe first')
    if args.phase == 'preflight':
        return 1 if preflight(engine, spec) else 0
    proof = json.loads((Path(args.stage) / 'proof.json').read_text())
    summary = batch(engine, spec, proof)
    ok = accepted(summary)
    log('ACCEPTANCE ' + ('19/19 identical across 76 observations' if ok else 'failed: not all 19 rows were stable and identical'))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
