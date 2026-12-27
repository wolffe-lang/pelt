#!/usr/bin/env python3
"""Compare a compiled pelt's selected mode with recorded Bash outcomes."""
import argparse
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))

from lib_bash_accounting import check_outcome
from lib_bash_oracle import (Refused, check_stage, checked_path, clean_environment, compare,
                             execute, local_path, materialize_expectation, sha256, shell_arguments)
import lib_oracle

DATA = TOOLS.parent / "tests/bash"
FLAG = "--bash-subset=bash-core-1"
POSIX_SOURCE = "local-posix-kept"
POSIX_EXPECTED = {
    # The inner printf has two fields; the final printf has only one.
    "stdout_hex": b"function=<global,x>\nglobal=<global>\n".hex(),
    "status": 0, "stderr_hex": "", "files": {}, "timed_out": False,
}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def report_fractional_clock(work):
    path = work / "read-t-clock-observation"
    measured = ""
    if not path.is_symlink() and path.is_file():
        try:
            with path.open(encoding="ascii") as f:
                measured = f.read(256).strip()
        except (OSError, UnicodeError):
            pass
    if not re.fullmatch(r"elapsed_ns=-?[0-9]+ requested_ns=[0-9]+ expected_min_ns=[0-9]+ expected_max_ns=[0-9]+ "
                        r"python=[0-9]+\.[0-9]+\.[0-9]+ clock=CLOCK_MONOTONIC", measured):
        measured = "measurement unavailable"
    print(f"TIMING read-t-fraction {measured}", flush=True)


def replay_case(binary, case, expected, *, flag=FLAG, as_sh=False, loader=None, scratch=None):
    with tempfile.TemporaryDirectory(prefix="pelt-bash-replay-", dir=scratch) as tmp:
        # Resolve the trusted temporary root, not a path beneath it.
        root = Path(tmp).resolve()
        home, work = root / "home", root / "work"
        home.mkdir(mode=0o700)
        work.mkdir(mode=0o700)
        for name, fixture in case["fixtures"].items():
            target = local_path(work, name)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(checked_path(DATA, fixture), target)
        if as_sh:
            alias = root / "sh"
            alias.symlink_to(binary)
            binary = alias
        source = checked_path(DATA, case["source"]).read_bytes()
        arguments, stdin, extra = shell_arguments(case, source)
        if case["invocation"] == "script":
            (root / "case.sh").write_bytes(source)
        argv = [str(binary), *([flag] if flag else []), *arguments]
        if loader is not None:
            argv = [str(loader), "--library-path", str(loader.parent), *argv]
        try:
            actual = execute([*argv, *case["argv"]], stdin, work, dict(clean_environment(home), **extra), 5,
                             case["effects"], core_limit=case.get("core_limit"))
        finally:
            if case["id"] == "read-t-fraction":
                report_fractional_clock(work)
    expected = materialize_expectation(case, expected, home)
    changes = compare(expected, actual, case["stderr"])
    if changes:
        return f"{', '.join(changes)}; got status={actual['status']} stdout={bytes.fromhex(actual['stdout_hex'])!r}"
    return ""


def replay(binary):
    stage = load(DATA / "stage.json")
    surface = load(DATA / "surfaces/bash-core-1.json")
    check_stage(DATA, stage, None, surface)
    cases = {case["id"]: case for case in stage["cases"] if case["role"] == "feature"}
    if POSIX_SOURCE not in cases:
        raise Refused(f"missing {POSIX_SOURCE} control source")
    failed = False

    def run(cid, case, expected, **kwargs):
        nonlocal failed
        result = replay_case(binary, case, expected, **kwargs)
        if result:
            print(f"FAIL {cid}: {result}", flush=True)
            failed = True
        else:
            print(f"PASS {cid}", flush=True)

    for cid, case in cases.items():
        expected = load(checked_path(DATA, case["expectation"]))
        check_outcome(expected)
        run(cid, case, expected)
    for name, flag, as_sh in (("default", "", False), ("posix", "--posix", False), ("sh", "", True)):
        run(f"local-control-{name}", cases[POSIX_SOURCE], POSIX_EXPECTED, flag=flag, as_sh=as_sh)
    return int(failed)


def verify_dash_control(binary, loader):
    pin = lib_oracle.identity(TOOLS.parent / "tests/diff/ORACLE")["dash"]
    if sha256(binary) != pin["sha256"]:
        raise Refused("dash program digest differs from the POSIX oracle")
    stage = load(DATA / "stage.json")
    case = next((case for case in stage["cases"] if case["id"] == POSIX_SOURCE), None)
    if case is None:
        raise Refused(f"missing {POSIX_SOURCE} control source")
    mismatch = replay_case(binary, case, POSIX_EXPECTED, flag="", loader=loader)
    if mismatch:
        print(f"FAIL local-control-dash: {mismatch}", flush=True)
        return 1
    print("PASS local-control-dash", flush=True)
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("pelt", type=Path, nargs="?")
    mode.add_argument("--dash-control", type=Path)
    parser.add_argument("--loader", type=Path, help="use the pinned dash image's ELF loader and sibling libraries")
    args = parser.parse_args()
    if args.loader and not args.dash_control:
        parser.error("--loader needs --dash-control")
    try:
        if args.dash_control:
            loader = args.loader.resolve(strict=True) if args.loader else None
            sys.exit(verify_dash_control(args.dash_control.resolve(strict=True), loader))
        sys.exit(replay(args.pelt.resolve(strict=True)))
    except (OSError, ValueError, TypeError, KeyError, lib_oracle.Refused) as error:
        print(f"bash replay: REFUSED: {error}", file=sys.stderr)
        sys.exit(2)
