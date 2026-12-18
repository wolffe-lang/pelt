"""Default-bash recorder primitives, separate from the POSIX recorders."""
import hashlib
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
import time


class Refused(ValueError):
    """The prerequisites or recording contract were not satisfied."""


# How a case reaches the shell. "i-pipe" is -i with the case on a pipe: the
# shell's interactive mode with no terminal, not a terminal session. Bash
# writes job-control notices and prompts to standard error there, so its
# standard error is not compared ("not-compared"), and only there.
INVOCATIONS = ("script", "command", "stream", "i-pipe")
STDERR_POLICIES = ("bytes", "presence", "location", "not-compared")
LOCATION = re.compile(rb"(?:pelt: )?([^:\n]+): line ([0-9]+): ")
CORE_LIMIT_READY = {"finite": "4096,8192\n", "unlimited-hard": "4096,unlimited\n"}


def shell_arguments(case, source):
    """-> (arguments after the shell and its mode flags, standard input, environment additions).

    A script case is run as ../case.sh, which the caller writes beside the
    working directory. The case's own argv follows these arguments.
    """
    kind = case["invocation"]
    if kind == "script":
        return ["../case.sh"], b"", {}
    if kind == "command":
        return ["-c", source.decode("utf-8"), "case.sh"], b"", {}
    if kind == "stream":
        return ["-s", "--"], source, {}
    if kind == "i-pipe":
        return ["-i", "-s", "--"], source, {"PS1": "", "PS2": ""}
    raise Refused(f"unknown invocation: {kind}")


def location(stderr_hex):
    """The file and line the first line of standard error names, or None.

    Bash writes "FILE: line N: ..."; pelt writes the same after its own name.
    """
    match = LOCATION.match(bytes.fromhex(stderr_hex).split(b"\n", 1)[0])
    return (match[1], int(match[2])) if match else None


def verify_identity(pin, observed):
    for name in ("package", "version", "package_sha256", "executable_sha256"):
        if not pin.get(name) or observed.get(name) != pin[name]:
            raise Refused(f"{name}: expected {pin.get(name)!r}, got {observed.get(name)!r}")


def clean_environment(home):
    # Never start with os.environ, even to subtract a list of known offenders.
    return {"HOME": str(home), "SHELL": "/bin/sh", "PATH": "/usr/bin:/bin", "LC_ALL": "C", "TZ": "UTC"}


def require_default(status):
    # builtin shopt -qo posix: 0 is on, 1 is off, anything else is not a probe.
    if status == 0:
        raise Refused("effective posix option is on")
    if status not in (0, 1):
        raise Refused(f"mode probe exited {status}")
    return {"posix": status == 0}


def local_path(root, name):
    if (not isinstance(name, str) or not name or name.startswith("/")
            or any(c in ("", ".", "..") for c in name.split("/"))):
        raise Refused(f"not a relative file path: {name!r}")
    path = root / name
    if path.resolve() != path.absolute():
        raise Refused(f"symlink not allowed: {name}")
    return path


def sha256(path):
    with path.open("rb") as stream:
        digest = hashlib.sha256()
        for block in iter(lambda: stream.read(65536), b""):
            digest.update(block)
        return digest.hexdigest()


def checked_path(root, spec):
    path = local_path(root, spec["path"])
    if not path.is_file() or sha256(path) != spec["sha256"]:
        raise Refused(f"missing or stale hash: {spec['path']}")
    return path


def file_effects(root, declared):
    files = {}
    for name in declared:
        path = local_path(root, name)
        try:
            mode = path.stat().st_mode
        except FileNotFoundError:
            files[name] = None
            continue
        if not stat.S_ISREG(mode):
            raise Refused(f"declared effect is not a regular file: {name}")
        with path.open("rb") as stream:
            files[name] = {"hex": read_bounded(stream).hex(), "mode": f"{stat.S_IMODE(mode):04o}"}
    return files


def read_bounded(stream):
    limit = 1024 * 1024
    data = stream.read(limit + 1)
    if len(data) > limit:
        raise Refused("captured stream or declared file exceeds 1 MiB")
    return data


def execute(argv, stdin, directory, env, timeout, effects, *, reap_tree=False, core_limit=None):
    """Capture raw streams even on timeout, without hanging on inherited pipes.

    Real recordings enable tree cleanup in their private Linux PID namespace.
    Portable controls start only a single directly owned process.
    """
    if reap_tree:
        import lib_reap
        if not lib_reap.subreaper():
            raise Refused("no child subreaper in oracle container")
        before = lib_reap.children()
    timed_out = False
    ready = None
    if core_limit is not None:
        if core_limit not in CORE_LIMIT_READY:
            raise Refused(f"unknown core-limit fixture: {core_limit}")
        # The fresh case's parent is outside the working directory and its effects.
        ready = directory.parent / "core-limit-ready"
        if ready.exists():
            raise Refused("stale core-limit readiness marker")
        launcher = Path(__file__).resolve().with_name("bash-core-limit-exec")
        argv = [sys.executable, "-I", "-B", str(launcher), core_limit, str(ready), *argv]
    with (tempfile.TemporaryFile(dir=directory) as inf,
          tempfile.TemporaryFile(dir=directory) as out,
          tempfile.TemporaryFile(dir=directory) as err):
        inf.write(stdin)
        inf.seek(0)
        try:
            proc = subprocess.Popen(argv, cwd=directory, env=env, stdin=inf, stdout=out, stderr=err)
        except FileNotFoundError as error:
            raise Refused(f"missing executable: {argv[0]}") from error
        with proc:
            try:
                proc.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                timed_out = True
                if reap_tree:
                    lib_reap.end_tree(proc.pid, before)
                else:
                    proc.kill()
                proc.wait(timeout=5)
            if reap_tree:
                # Even an otherwise successful case may not leave live children.
                leaked = lib_reap.children() - before
                if leaked:
                    # The original process has been waited for. Only act on
                    # descendants now owned by this subreaper, not its old PID.
                    lib_reap.end_tree(None, before)
                deadline = time.monotonic() + 2
                while lib_reap.children() - before:
                    lib_reap.reap_adopted(before)
                    if time.monotonic() >= deadline:
                        raise Refused("case descendants were not reaped")
                    time.sleep(0.01)
                if leaked and not timed_out:
                    raise Refused("case left descendants after exit")
        out.seek(0)
        err.seek(0)
        stdout, stderr = read_bounded(out), read_bounded(err)
    if ready is not None:
        if not ready.is_file() or ready.read_text(encoding="ascii") != CORE_LIMIT_READY[core_limit]:
            raise Refused(f"core-limit fixture {core_limit} lacked exact readiness: {stderr[:256]!r}")
    return {"status": proc.returncode, "stdout_hex": stdout.hex(), "stderr_hex": stderr.hex(),
            "files": file_effects(directory, effects), "timed_out": timed_out}


def recorded_scratch_home(case):
    if "stdout_scratch_home" not in case:
        return None
    home = case["stdout_scratch_home"]
    if (case["id"] != "braces-expansion-order" or not isinstance(home, str)
            or not re.fullmatch(r"/scratch/case\.[a-z0-9_]+/home", home)):
        raise Refused("stdout scratch home is only for the recorded brace tilde row")
    return home


def materialize_expectation(case, expected, home):
    """Bind the one recorded tilde line to this execution's isolated HOME."""
    recorded = recorded_scratch_home(case)
    if recorded is None:
        return expected
    home = str(home)
    if not home.startswith("/") or "\n" in home or "\r" in home:
        raise Refused("invalid runtime scratch HOME")
    lines = bytes.fromhex(expected["stdout_hex"]).splitlines(keepends=True)
    marker = f"tilde=<{recorded}>\n".encode()
    if lines.count(marker) != 1:
        raise Refused("expected exactly one recorded tilde line")
    lines[lines.index(marker)] = f"tilde=<{home}>\n".encode()
    return dict(expected, stdout_hex=b"".join(lines).hex())


def compare(expected, actual, stderr):
    if stderr not in STDERR_POLICIES:
        raise Refused(f"unknown stderr comparison: {stderr}")
    if actual["timed_out"] or expected["timed_out"]:
        return ["timeout"]
    changes = [key for key, field in (("status", "status"), ("stdout", "stdout_hex"), ("files", "files"))
               if expected[field] != actual[field]]
    if stderr == "location":
        where = location(expected["stderr_hex"])
        if where is None:
            raise Refused("expected standard error names no file and line")
        if location(actual["stderr_hex"]) != where:
            changes.append("stderr")
    elif stderr != "not-compared":
        transform = bool if stderr == "presence" else str
        if transform(expected["stderr_hex"]) != transform(actual["stderr_hex"]):
            changes.append("stderr")
    return changes


def check_stage(root, stage, executed, surface, *, recording=False):
    """Validate the stage and its independent inventory of executed case IDs."""
    if stage["schema"] != 1 or stage["surface"] != surface["surface"]:
        raise Refused("unknown stage schema or surface")
    features = {feature["id"]: feature for feature in surface["features"]}
    cases = {}
    for case in stage["cases"]:
        cid = case["id"]
        if not re.fullmatch(r"[a-z0-9-]+", cid) or cid in cases:
            raise Refused(f"invalid or duplicate case ID: {cid}")
        cases[cid] = case
        if case["invocation"] not in INVOCATIONS or case["stderr"] not in STDERR_POLICIES:
            raise Refused(f"unknown invocation or stderr policy: {cid}")
        if (case["invocation"] == "i-pipe") != (case["stderr"] == "not-compared"):
            raise Refused(f"standard error is left uncompared for -i on a pipe, and only there: {cid}")
        if case["role"] == "feature":
            if case["feature"] not in features or cid not in features[case["feature"]]["rows"]:
                raise Refused(f"unknown feature or row mapping: {cid} ({case['feature']})")
        elif case["role"] != "harness" or case.get("feature") is not None:
            raise Refused(f"unknown case role or harness feature mapping: {cid}")
        if not isinstance(case["argv"], list) or not all(isinstance(a, str) and "\0" not in a for a in case["argv"]):
            raise Refused(f"invalid argv: {cid}")
        if "core_limit" in case:
            if (case.get("feature") != "builtin.ulimit-core" or
                    case["invocation"] != "script" or
                    not isinstance(case["core_limit"], str) or
                    case["core_limit"] not in CORE_LIMIT_READY):
                raise Refused(f"invalid core-limit fixture: {cid}")
        elif case.get("feature") == "builtin.ulimit-core":
            raise Refused(f"missing core-limit fixture: {cid}")
        checked_path(root, case["source"])
        recorded_scratch_home(case)
        for name, fixture in case["fixtures"].items():
            local_path(root, name)
            checked_path(root, fixture)
        if len(set(case["effects"])) != len(case["effects"]):
            raise Refused(f"duplicate declared effect: {cid}")
        for name in case["effects"]:
            local_path(root, name)
        if not recording or case.get("expectation") is not None:
            checked_path(root, case["expectation"])
    if not cases:
        raise Refused("empty stage inventory")
    if executed is not None and set(cases) != set(executed):
        raise Refused(f"execution inventory differs: missing={sorted(set(cases) - set(executed))}, "
                      f"unknown={sorted(set(executed) - set(cases))}")
    for fid, feature in features.items():
        evidence = feature["evidence"]
        if feature["status"] != "implemented":
            if evidence:
                raise Refused(f"{fid}: a planned or different feature cannot claim coverage")
            continue
        rows = set(feature["rows"])
        if (not rows or rows != set(evidence) or not rows <= cases.keys()
                or any(cases[row].get("feature") != fid or cases[row].get("expectation") is None for row in rows)
                or (executed is not None and any(executed[row] != "pass" for row in rows))):
            raise Refused(f"{fid}: implemented without required coverage")
