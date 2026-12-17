"""Run one arm inside its own container and print one JSON observation.

    python3 -I -B /harness/supervise.py run SPEC
    python3 -I -B /harness/supervise.py probe SPEC

SPEC is JSON: argv, env, cwd, timeout, stream_bytes, roots ([mount, prefix]
pairs, the writable mounts whose final contents are the run's effects) and
dirs (empty directories made before the run, the same in every arm).

The arm gets exactly SPEC's environment, standard input from /dev/null,
umask 022 and the cwd, and nothing else from this process. Its two streams
are read apart and kept as raw bytes. The arm fails as `timeout` past its
limit, `truncated` when a stream passes its cap, `descriptor-leak` when a
stream stays open after the arm exits, and `survivors` when any process it
started outlives it. When this process exits, the container's first process
exits and the kernel ends everything left in the container.

`probe` reports the isolation as the arm would see it: identity, groups,
capabilities, no-new-privileges, seccomp, cgroup limits, CPU affinity,
resource limits, mounts, network interfaces, the pinned packages and program
digests, and the output of a child run with SPEC's environment.
"""
import errno
import hashlib
import json
import os
import resource
import selectors
import socket
import stat
import subprocess
import sys
import time


def snapshot(roots):
    """Every path under each root: a directory's mode, a file's mode and bytes, a link's target."""
    files, dirs = {}, {}

    def unreadable(error):
        # A directory the arm made unreadable is an effect too, never skipped.
        if error.filename:
            files[error.filename + '/'] = {'unreadable': errno.errorcode.get(error.errno, str(error.errno))}
    for mount, prefix in roots:
        if not os.path.isdir(mount):
            continue
        for top, subdirs, names in os.walk(mount, onerror=unreadable):
            subdirs.sort()
            for name in sorted(subdirs + names):
                path = os.path.join(top, name)
                rel = prefix + path[len(mount):]
                info = os.lstat(path)
                mode = '%04o' % stat.S_IMODE(info.st_mode)
                if stat.S_ISDIR(info.st_mode):
                    dirs[rel] = mode
                elif stat.S_ISREG(info.st_mode):
                    try:
                        with open(path, 'rb') as handle:
                            files[rel] = {'mode': mode, 'hex': handle.read().hex()}
                    except OSError as error:
                        files[rel] = {'mode': mode, 'unreadable': errno.errorcode.get(error.errno, str(error.errno))}
                elif stat.S_ISLNK(info.st_mode):
                    files[rel] = {'symlink': os.readlink(path)}
                else:
                    files[rel] = {'type': stat.S_IFMT(info.st_mode), 'mode': mode}
    return files, dirs


def processes():
    """Every process in this container but the init and this supervisor."""
    found = []
    for name in os.listdir('/proc'):
        if not name.isdigit() or int(name) in (1, os.getpid()):
            continue
        try:
            with open('/proc/%s/stat' % name) as handle:
                state = handle.read().rsplit(')', 1)[1].split()[0]
            with open('/proc/%s/cmdline' % name, 'rb') as handle:
                cmdline = handle.read().replace(b'\0', b' ').decode(errors='replace').strip()
        except OSError:
            continue
        found.append({'pid': int(name), 'state': state, 'cmdline': cmdline})
    return found


def run(spec):
    os.umask(0o022)
    for path in spec['dirs']:
        os.mkdir(path, 0o755)
    before = snapshot(spec['roots'])
    cap = spec['stream_bytes']
    started = time.monotonic()
    child = subprocess.Popen(spec['argv'], env=spec['env'], cwd=spec['cwd'], stdin=subprocess.DEVNULL,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, close_fds=True)
    streams = {child.stdout: bytearray(), child.stderr: bytearray()}
    selector = selectors.DefaultSelector()
    for handle in streams:
        os.set_blocking(handle.fileno(), False)
        selector.register(handle, selectors.EVENT_READ)
    error = None
    exited_at = None
    deadline = started + spec['timeout']
    while True:
        now = time.monotonic()
        if exited_at is None and child.poll() is not None:
            exited_at = now
        if exited_at is not None and not selector.get_map():
            break
        if now >= deadline:
            error = 'timeout'
            break
        if exited_at is not None and now - exited_at > 2.0:
            error = 'descriptor-leak'
            break
        if not selector.get_map():
            time.sleep(0.02)
            continue
        for key, _ in selector.select(timeout=0.05):
            chunk = os.read(key.fileobj.fileno(), 65536)
            if not chunk:
                selector.unregister(key.fileobj)
                continue
            streams[key.fileobj].extend(chunk)
            if len(streams[key.fileobj]) > cap:
                error = 'truncated'
        if error:
            break
    if error and child.poll() is None:
        child.kill()  # the one process this supervisor started
    status = child.wait(timeout=5)
    elapsed = time.monotonic() - started
    left = processes()
    if not error:
        time.sleep(0.2)
        left = [p for p in processes() if p['state'] != 'Z']
        if left:
            error = 'survivors'
    after = snapshot(spec['roots'])
    out, err = (bytes(streams[child.stdout][:cap]), bytes(streams[child.stderr][:cap]))
    return {
        'code': status if status >= 0 else None, 'signal': -status if status < 0 else None,
        'out': out.hex(), 'err': err.hex(), 'files': after[0], 'dirs': after[1],
        'before': {'files': before[0], 'dirs': before[1]}, 'error': error,
        'survivors': left, 'seconds': round(elapsed, 3),
    }


def status_fields():
    fields = {}
    with open('/proc/self/status') as handle:
        for line in handle:
            key, _, value = line.partition(':')
            fields[key] = value.strip()
    return fields


def read(path):
    try:
        with open(path) as handle:
            return handle.read().strip()
    except OSError as error:
        return 'unreadable: %s' % error.strerror


def mounts():
    found = []
    with open('/proc/self/mountinfo') as handle:
        for line in handle:
            left, _, right = line.partition(' - ')
            parts = left.split()
            kind, source, extra = (right.split() + ['', '', ''])[:3]
            found.append({'target': parts[4], 'options': parts[5], 'fstype': kind, 'super': extra})
    return found


def digest(path):
    try:
        with open(path, 'rb') as handle:
            return hashlib.sha256(handle.read()).hexdigest()
    except OSError as error:
        return 'unreadable: %s' % error.strerror


def probe(spec):
    fields = status_fields()
    limits = {name: resource.getrlimit(getattr(resource, name)) for name in
              ('RLIMIT_FSIZE', 'RLIMIT_NOFILE', 'RLIMIT_NPROC', 'RLIMIT_CORE')}
    try:
        connection = socket.create_connection(('192.0.2.1', 53), timeout=2)
        connection.close()
        network = 'connected'
    except OSError as error:
        network = errno.errorcode.get(error.errno, str(error.errno)) if error.errno else type(error).__name__
    with open('/proc/net/dev') as handle:
        interfaces = sorted(line.split(':')[0].strip() for line in handle.readlines()[2:])
    masked = {}
    for name in spec['masked']:
        path = '/usr/bin/' + name
        if os.path.lexists(path):
            real = os.path.realpath(path)
            masked[name] = {'real': real, 'size': os.stat(real).st_size, 'executable': os.access(real, os.X_OK)}
    packages = {}
    local = '/var/lib/pacman/local'
    for entry in sorted(os.listdir(local)):
        try:
            with open(os.path.join(local, entry, 'desc')) as handle:
                desc = handle.read().split('\n')
        except OSError:
            continue
        name, version = desc[desc.index('%NAME%') + 1], desc[desc.index('%VERSION%') + 1]
        if name in spec['packages']:
            packages[name] = version
    children = [run(dict(spec, argv=argv, dirs=[])) for argv in spec['children']]
    programs = {p: digest('/usr/bin/' + p) for p in spec['programs']}
    scratch = {}
    for mount, _prefix in spec['roots']:
        info = os.stat(mount)
        scratch[mount] = {'uid': info.st_uid, 'gid': info.st_gid, 'mode': '%04o' % stat.S_IMODE(info.st_mode)}
    return {
        'uid': os.getuid(), 'euid': os.geteuid(), 'gid': os.getgid(), 'groups': os.getgroups(),
        'status': {k: fields.get(k) for k in ('Uid', 'Gid', 'Groups', 'CapInh', 'CapPrm', 'CapEff', 'CapBnd',
                                                'CapAmb', 'NoNewPrivs', 'Seccomp')},
        'cgroup': {name: read('/sys/fs/cgroup/' + name) for name in
                   ('cpu.max', 'memory.max', 'memory.swap.max', 'pids.max')},
        'affinity': sorted(os.sched_getaffinity(0)), 'rlimits': limits,
        'mounts': mounts(), 'network': network, 'interfaces': interfaces, 'hostname': socket.gethostname(),
        'masked_present': masked, 'packages': packages, 'programs': programs, 'scratch_roots': scratch,
        'pelt': digest('/opt/pelt/pelt'), 'child': children,
    }


def main(argv):
    action, spec = argv[0], json.loads(argv[1])
    result = run(spec) if action == 'run' else probe(spec)
    sys.stdout.write(json.dumps(result, sort_keys=True) + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
