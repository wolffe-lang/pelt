"""Stage the pinned public entry files and their fixtures, outside the checkout.

    python3 -I -B ci/entry-check/stage.py fetch DEST
    python3 -I -B ci/entry-check/stage.py local SOURCES DEST

`fetch` reads each repository anonymously over https at its pinned commit: no
token, no credential helper, no global or system git configuration. A
repository that refuses an anonymous listing is refused before any of its
files are read. Every file is checked by its git blob id and mode at that
commit; the entry files by SHA-256 as well. Only the listed files are copied
into DEST/repos/<name>/; the git objects stay in DEST/git/, which no run
mounts. `local` stages the same tree from files already on disk (one directory
per repository name) for a rehearsal with no network; it checks blob ids but
cannot see modes or the commit.

Fixtures are generated here, deterministically, and checked against the
digests the inventory pins: the 018 shard table, the 012 shard listings, the
static ELF for 015, the two serial logs, the pair verdicts for 064 and 151
and the help bytes of the four PAX tools. The help bytes are computed from
the scripts' own header by the rule the scripts print it with, never by
running a shell.
"""
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import struct
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import account  # noqa: E402

SCREEN_LOG = b'preamble\nPAX: the screen\nscreen: discard\nmemory: 123 bytes\nmarker\n'
CONSOLE_LOG = b'noise\r\nPAX: the console\r\nscreen: discard\r\nframes: 42\r\nmarker\r\n'
PINNED_SHARDS = {'run_corpus': 1, 'divergence': 1, 'region_machine': 1, 'doc_truth': 2,
                 'rule_registry': 2, 'export': 3, 'cli': 3, 'fuzz_smoke': 3, 'doc': 3}


def require(ok, why):
    if not ok:
        raise ValueError(why)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def git_blob_id(data):
    return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()


def cksum(data):
    """POSIX cksum: CRC-32 (0x04C11DB7, unreflected) over the bytes, then the length."""
    crc = 0

    def step(crc, byte):
        crc ^= byte << 24
        for _ in range(8):
            crc = ((crc << 1) ^ 0x04C11DB7) if crc & 0x80000000 else crc << 1
            crc &= 0xFFFFFFFF
        return crc
    for byte in data:
        crc = step(crc, byte)
    n = len(data)
    while n:
        crc = step(crc, n & 0xFF)
        n >>= 8
    return ~crc & 0xFFFFFFFF


def shard_of(name):
    return PINNED_SHARDS.get(name, cksum(name.encode()) % 3 + 1)


def targets(test_names):
    return ['lib', 'bins', 'doc'] + [Path(n).name[:-len('.rs')] for n in test_names]


def plan_lines(test_names):
    return sorted('%d\t%s' % (shard_of(t), t) for t in targets(test_names))


def shard_listings(test_names):
    """Three ubuntu shard listings that partition the declared targets."""
    shards = {1: [], 2: [], 3: []}
    for t in sorted(set(targets(test_names))):
        shards[shard_of(t)].append(t)
    require(all(len(v) >= 2 for v in shards.values()), 'every shard needs two targets')
    files = {}
    for n, names in shards.items():
        d = 'artifacts/test-binaries-ubuntu-shard-%d/' % n
        files[d + 'test-binaries.txt'] = ''.join(t + '\n' for t in names).encode()
        files[d + 'test-names.txt'] = ''.join('%s\tfixture_only\tok\n' % t for t in names).encode()
    return files


def static_elf():
    """A static ET_EXEC x86-64 program (exit 0) with .text and .shstrtab only."""
    code = bytes.fromhex('b83c00000031ff0f05')  # mov eax, 60; xor edi, edi; syscall
    shstr = b'\0.text\0.shstrtab\0'
    text_off = 64 + 56
    load_size = text_off + len(code)
    shstr_off = load_size
    sh_off = (shstr_off + len(shstr) + 7) & ~7
    base = 0x400000
    ident = b'\x7fELF' + bytes([2, 1, 1, 0]) + bytes(8)
    header = ident + struct.pack('<HHIQQQIHHHHHH', 2, 0x3E, 1, base + text_off, 64, sh_off, 0, 64, 56, 1, 64, 3, 2)
    phdr = struct.pack('<IIQQQQQQ', 1, 5, 0, base, base, load_size, load_size, 0x1000)
    body = header + phdr + code + shstr
    body += bytes(sh_off - len(body))
    null = bytes(64)
    text = struct.pack('<IIQQQQIIQQ', 1, 1, 6, base + text_off, text_off, len(code), 0, 0, 1, 0)
    strtab = struct.pack('<IIQQQQIIQQ', 7, 3, 0, 0, shstr_off, len(shstr), 0, 0, 1, 0)
    return body + null + text + strtab


def help_bytes(script):
    """`sed -n '2,/^set -e/p' "$0" | sed '$d; s/^# \\{0,1\\}//'` over the script's own bytes."""
    lines = script.decode('utf-8').split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    picked = [lines[1]]
    for line in lines[2:]:
        picked.append(line)
        if line.startswith('set -e'):
            break
    else:
        raise ValueError('no set -e line ends the header')
    picked.pop()
    out = []
    for line in picked:
        if line.startswith('# '):
            line = line[2:]
        elif line.startswith('#'):
            line = line[1:]
        out.append(line + '\n')
    return ''.join(out).encode()


def pair_lines(paths, prefix, alike, apart):
    names = sorted(p.rsplit('/', 1)[1][:-2] for p in paths if p.endswith('.a'))
    lines = []
    for n in names:
        if n.startswith('same-'):
            lines.append('PASS %s selftest %s: %s' % (prefix, n, alike))
        elif n.startswith('differ-'):
            lines.append('PASS %s selftest %s: %s' % (prefix, n, apart))
        else:
            raise ValueError('pair neither same nor differ: ' + n)
    return lines


def fixtures(spec, sources):
    """Every fixture file (path under /fixtures -> bytes) and the proofs the observer reads."""
    files = {'screen.log': SCREEN_LOG, 'console.log': CONSOLE_LOG, 'static-exec': static_elf()}
    files.update(shard_listings(spec['test_names']))
    pax = spec['blobs']['wolffe-lang/pax']
    proof = {
        'plan': plan_lines(spec['test_names']),
        'static': sha256(files['static-exec']),
        'leaves': list(spec['leaves']),
        '064': pair_lines([p for p in pax if p.startswith('tests/mpx3-screen.d/selftest/')], 'V4',
                          'stripped alike', 'stripped apart'),
        '151': pair_lines([p for p in pax if p.startswith('tests/mpx6-triage.d/selftest/')], 'T2',
                          'masked alike', 'masked apart'),
    }
    for key, path in (('161', 'tools/build-kernel'), ('257', 'tools/qemu-fault'),
                      ('259', 'tools/qemu-halt'), ('261', 'tools/qemu-run')):
        proof[key] = sha256(help_bytes(sources['wolffe-lang/pax'][path]))
    return files, proof


def check_proofs(spec, files, proof):
    pins = spec['proofs']
    got = {
        'plan': sha256(''.join(x + '\n' for x in proof['plan']).encode()),
        'static': proof['static'],
        'artifacts': sha256(json.dumps({k: sha256(v) for k, v in sorted(files.items())
                                        if k.startswith('artifacts/')}, sort_keys=True).encode()),
        'logs': sha256(files['screen.log'] + b'\0' + files['console.log']),
        '064': proof['064'],
        '151': proof['151'],
        'help': {k: proof[k] for k in ('161', '257', '259', '261')},
    }
    for key, value in got.items():
        require(pins[key] == value, 'fixture proof differs from its pin: ' + key)
    anchors = dict(line.split('\t')[::-1] for line in proof['plan'])
    require(anchors['doc_truth'] == '2' and anchors['fuzz_smoke'] == '3' and anchors['lib'] in '123',
            'manual shard anchors')
    require(len(proof['plan']) == len(spec['test_names']) + 3, 'shard table size')


def write(path, data, mode):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    os.chmod(path, mode)


def materialize(spec, sources, modes, dest):
    """Write repos/<name>/ and fixtures/ under DEST; return the manifest."""
    require(not dest.exists() or not any(dest.iterdir()), 'destination is not empty')
    manifest = {'base': spec['base'], 'revisions': spec['revisions'], 'repos': {}, 'fixtures': {}}
    for repo, files in spec['blobs'].items():
        root = dest / 'repos' / repo.split('/')[1]
        root.mkdir(parents=True)
        listing = {}
        for path, oid in files.items():
            data = sources[repo][path]
            require(git_blob_id(data) == oid, 'blob id differs: %s %s' % (repo, path))
            mode = modes[repo][path]
            require(mode in ('100644', '100755'), 'unexpected git mode: %s %s' % (path, mode))
            write(root / path, data, 0o755 if mode == '100755' else 0o644)
            listing[path] = {'sha256': sha256(data), 'mode': mode, 'oid': oid}
        if repo == 'wolffe-lang/wolf-interp':
            # The shard scripts read only these names, so the files stay empty.
            for name in spec['test_names']:
                write(root / name, b'', 0o644)
                listing[name] = {'sha256': sha256(b''), 'mode': '100644', 'oid': None}
        if repo == 'wolffe-lang/den':
            # The mount point of the run's writable target/ directory.
            (root / 'target').mkdir()
        manifest['repos'][repo] = listing
    for case in spec['cases']:
        data = sources[case['repo']][case['argv'][0]]
        require(sha256(data) == case['sha256'], 'entry digest differs: ' + case['id'])
    # The preflight's own scripts: a good run and one planted mismatch each.
    manifest['preflight'] = {}
    for script in sorted((HERE / 'preflight').iterdir()):
        data = script.read_bytes()
        write(dest / 'repos' / 'preflight' / script.name, data, 0o644)
        manifest['preflight'][script.name] = sha256(data)
    files, proof = fixtures(spec, sources)
    check_proofs(spec, files, proof)
    for rel, data in sorted(files.items()):
        write(dest / 'fixtures' / rel, data, 0o644)
        manifest['fixtures'][rel] = sha256(data)
    (dest / 'proof.json').write_text(json.dumps(proof, indent=1, sort_keys=True) + '\n')
    manifest['proof'] = sha256((dest / 'proof.json').read_bytes())
    for d in [dest] + [p for p in dest.rglob('*') if p.is_dir()]:
        os.chmod(d, 0o755)
    return manifest


def anonymous_git_env(home):
    env = {'PATH': os.environ['PATH'], 'HOME': str(home), 'GIT_TERMINAL_PROMPT': '0',
           'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': os.devnull, 'GIT_ASKPASS': '/bin/false',
           'SSH_ASKPASS': '/bin/false', 'LC_ALL': 'C'}
    return env


def git(env, *args, data=False):
    result = subprocess.run(['git', '-c', 'credential.helper=', '-c', 'core.askPass=/bin/false', *args],
                            env=env, capture_output=True, timeout=300)
    if result.returncode:
        raise ValueError('git %s: %s' % (' '.join(args[:3]), result.stderr.decode(errors='replace').strip()))
    return result.stdout if data else result.stdout.decode()


def fetch(spec, dest):
    gitdir = dest / 'git'
    home = dest / 'git-home'
    home.mkdir(parents=True)
    env = anonymous_git_env(home)
    sources, modes = {}, {}
    for repo, rev in sorted(spec['revisions'].items()):
        url = 'https://github.com/%s.git' % repo
        # An anonymous listing succeeds only for a public repository.
        heads = git(env, 'ls-remote', '--heads', url)
        require(heads.strip(), 'anonymous listing refused: ' + repo)
        print('PUBLIC %s (anonymous listing, %d heads)' % (repo, len(heads.splitlines())), flush=True)
        bare = gitdir / repo.split('/')[1]
        git(env, 'clone', '--quiet', '--bare', '--filter=blob:none', '--depth=1', url, str(bare))
        git(env, '-C', str(bare), 'fetch', '--quiet', '--depth=1', 'origin', rev)
        require(git(env, '-C', str(bare), 'rev-parse', rev + '^{commit}').strip() == rev, 'commit ' + repo)
        tree = {}
        for line in git(env, '-C', str(bare), 'ls-tree', '-r', '--full-tree', rev).splitlines():
            meta, path = line.split('\t', 1)
            mode, kind, oid = meta.split()
            tree[path] = (mode, kind, oid)
        if repo == 'wolffe-lang/wolf-interp':
            names = sorted(p for p in tree if p.startswith('tests/') and p.count('/') == 1 and p.endswith('.rs'))
            require(names == spec['test_names'], 'tests/*.rs names differ from the pin')
        sources[repo], modes[repo] = {}, {}
        for path, oid in spec['blobs'][repo].items():
            require(path in tree and tree[path][1] == 'blob' and tree[path][2] == oid, 'pinned blob: %s %s' % (repo, path))
            require(tree[path][0] == spec['modes'][repo][path], 'pinned mode: %s %s' % (repo, path))
            data = git(env, '-C', str(bare), 'cat-file', 'blob', oid, data=True)
            require(git_blob_id(data) == oid, 'fetched blob: %s %s' % (repo, path))
            sources[repo][path] = data
            modes[repo][path] = tree[path][0]
        print('FETCHED %s %s files=%d' % (repo, rev, len(sources[repo])), flush=True)
    return sources, modes


def load_local(spec, root):
    sources = {}
    for repo, files in spec['blobs'].items():
        sources[repo] = {p: (root / repo.split('/')[1] / p).read_bytes() for p in files}
    return sources


def main(argv):
    spec = account.load()
    if argv[:1] == ['fetch'] and len(argv) == 2:
        dest = Path(argv[1]).resolve()
        dest.mkdir(parents=True, exist_ok=True)
        sources, modes = fetch(spec, dest / 'work')
        stage = dest / 'stage'
    elif argv[:1] == ['local'] and len(argv) == 3:
        sources = load_local(spec, Path(argv[1]))
        modes = spec['modes']
        stage = Path(argv[2]).resolve()
    else:
        print(__doc__, file=sys.stderr)
        return 2
    manifest = materialize(spec, sources, modes, stage)
    text = json.dumps(manifest, indent=1, sort_keys=True) + '\n'
    (stage / 'manifest.json').write_text(text)
    count = sum(len(v) for v in manifest['repos'].values())
    print('STAGED files=%d fixtures=%d manifest=%s' % (count, len(manifest['fixtures']), sha256(text.encode())))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
