#!/usr/bin/env python3
"""Prove Podman excludes Docker's fallback without logging in or pulling."""
import base64
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

REGISTRY = "anonymous-auth.invalid"
PROBE_USER = "probe"
NO_LOGIN = f"Error: not logged into {REGISTRY}"


def verify_lookup(lookup, clean, auth_file):
    fallback = lookup(clean)
    if fallback.returncode != 0 or fallback.stdout.strip() != PROBE_USER:
        raise SystemExit(f"FAIL podman-anonymous-auth: Docker fallback control did not find the fixture: {fallback.stderr.strip()}")
    isolated = lookup(dict(clean, REGISTRY_AUTH_FILE=str(auth_file)))
    # A fresh runtime directory can trigger rootless cgroup warnings; they
    # do not change the lookup result. All other stderr remains evidence.
    errors = [line for line in isolated.stderr.splitlines()
              if not (line.startswith('time="') and "level=warning" in line)]
    if isolated.returncode == 0 or isolated.stdout or errors != [NO_LOGIN]:
        raise SystemExit(f"FAIL podman-anonymous-auth: explicit empty auth did not exclude the fallback: {isolated.stderr.strip()}")


def selftest():
    warnings = "".join(f'time="2026-01-01T00:00:00Z" level=warning msg="{msg}"\n' for msg in (
        "The cgroupv2 manager is set to systemd but there is no systemd user session available",
        "For using systemd, you may need to log in using a user session",
        "Alternatively, you can enable lingering with: `loginctl enable-linger 1001` (possibly as root)",
        "Falling back to --cgroup-manager=cgroupfs",
    ))
    answer = warnings + NO_LOGIN + "\n"
    for status, stdout, stderr, accepted in (
        (125, "", answer, True),
        (125, "", warnings, False),
        (125, "", answer + 'time="2026-01-01" level=error msg="unexpected"\n', False),
        (125, "probe\n", answer, False),
        (0, "", answer, False),
    ):
        def stub(env):
            if "REGISTRY_AUTH_FILE" not in env:
                return subprocess.CompletedProcess([], 0, PROBE_USER + "\n", "")
            return subprocess.CompletedProcess([], status, stdout, stderr)

        try:
            verify_lookup(stub, {}, "/fixture/empty.json")
        except SystemExit:
            if accepted:
                raise
        else:
            if not accepted:
                raise SystemExit("FAIL podman-anonymous-auth-selftest: accepted an invalid lookup")
    print("PASS podman-anonymous-auth-selftest: warnings do not replace the required error")


def main():
    auth_file = Path(os.environ["REGISTRY_AUTH_FILE"])
    if not auth_file.is_absolute() or auth_file.read_bytes() != b"{}\n":
        raise SystemExit("FAIL podman-anonymous-auth: expected an absolute path to the empty auth file")
    with tempfile.TemporaryDirectory(dir=os.environ["RUNNER_TEMP"], prefix="podman-auth-probe-") as temp:
        root = Path(temp)
        docker = root / ".docker"
        runtime = root / "runtime"
        config = root / "config"
        for directory in (docker, runtime, config):
            directory.mkdir()
        sample = base64.b64encode(b"probe:fixture").decode("ascii")
        (docker / "config.json").write_text(json.dumps({"auths": {REGISTRY: {"auth": sample}}}))
        clean = {"HOME": temp, "SHELL": "/bin/sh", "PATH": os.environ["PATH"],
                 "XDG_CONFIG_HOME": str(config), "XDG_RUNTIME_DIR": str(runtime), "LC_ALL": "C"}

        def lookup(env):
            return subprocess.run(["podman", "login", "--get-login", REGISTRY], cwd=root, env=env,
                                  capture_output=True, text=True, timeout=15)

        verify_lookup(lookup, clean, auth_file)
    print("PASS podman-anonymous-auth: explicit empty auth excludes Docker config")


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--selftest"]):
        raise SystemExit("usage: ci/podman-anonymous-test.py [--selftest]")
    selftest()
    if not sys.argv[1:]:
        main()
