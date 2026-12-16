#!/usr/bin/env python3
"""Prove Podman excludes Docker's fallback without logging in or pulling."""
import base64
import json
import os
from pathlib import Path
import subprocess
import tempfile

REGISTRY = "anonymous-auth.invalid"
PROBE_USER = "probe"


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

        fallback = lookup(clean)
        if fallback.returncode != 0 or fallback.stdout.strip() != PROBE_USER:
            raise SystemExit(f"FAIL podman-anonymous-auth: Docker fallback control did not find the fixture: {fallback.stderr.strip()}")
        isolated = lookup(dict(clean, REGISTRY_AUTH_FILE=str(auth_file)))
        if (isolated.returncode == 0 or isolated.stdout
                or isolated.stderr.strip() != f"Error: not logged into {REGISTRY}"):
            raise SystemExit(f"FAIL podman-anonymous-auth: explicit empty auth did not exclude the fallback: {isolated.stderr.strip()}")
    print("PASS podman-anonymous-auth: explicit empty auth excludes Docker config")


if __name__ == "__main__":
    main()
