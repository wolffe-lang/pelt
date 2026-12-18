"""Synchronize pipeline stages and the owned async case without sleep ordering."""
import fcntl
import os
from pathlib import Path
import sys
import time


def wait_file(path):
    deadline = time.monotonic() + 3
    while not path.exists():
        if time.monotonic() >= deadline:
            raise TimeoutError(f"missing synchronization marker: {path}")
        time.sleep(0.01)


if sys.argv[1] == "last":
    lock = open("stage-lock", "w", encoding="ascii")
    fcntl.flock(lock, fcntl.LOCK_EX)
    Path("last-holds-lock").touch()
    # Process exit releases the lock; the first stage cannot acquire it sooner.
    os._exit(19)
elif sys.argv[1] == "first":
    wait_file(Path("last-holds-lock"))
    with open("stage-lock", "r", encoding="ascii") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
    sys.exit(27)
elif sys.argv[1] == "background":
    wait_file(Path("release-background"))
    sys.exit(29)
else:
    raise ValueError("unknown synchronization role")
