"""Control for the fractional-read fixture's clock across two processes."""
import subprocess
import sys
import tempfile
from pathlib import Path


FIXTURE = Path(__file__).resolve().parents[1] / "tests/bash/fixtures/timed-read-writer.py"
ROW = "fixture-fractional-shared-clock"
DRIVER = """
import runpy
import sys
import time

fixture, phase, private_ns, shared_ns = sys.argv[1:]
time.monotonic_ns = lambda: int(private_ns)

def clock_ns(clock):
    if clock != time.CLOCK_MONOTONIC:
        raise ValueError('expected the system monotonic clock')
    return int(shared_ns)

time.clock_gettime_ns = clock_ns
sys.argv = [fixture, phase]
runpy.run_path(fixture, run_name='__main__')
"""


def check_fractional_clock(root, env):
    for phase, private_ns, shared_ns in (("begin-clock", 1_000_000_000, 20_000_000_000),
                                          ("check-clock", 1_007_000_000, 20_350_000_000)):
        # The two fresh processes have unrelated monotonic_ns origins.
        # They see 350 ms on the system clock and 7 ms on the private clocks.
        result = subprocess.run([sys.executable, "-I", "-B", "-c", DRIVER, str(FIXTURE), phase,
                                 str(private_ns), str(shared_ns)], cwd=root, env=env,
                                stdin=subprocess.DEVNULL, capture_output=True, timeout=5)
        wanted = b"fractional deadline observed\n" if phase == "check-clock" else b""
        if (result.returncode, result.stdout, result.stderr) != (0, wanted, b""):
            return f"{phase}: status={result.returncode}, stdout={result.stdout!r}, stderr={result.stderr!r}"
    version = ".".join(map(str, sys.version_info[:3]))
    measured = (root / "read-t-clock-observation").read_text(encoding="ascii").strip()
    expected = ("elapsed_ns=350000000 requested_ns=350000000 expected_min_ns=210000000 "
                f"expected_max_ns=2400000000 python={version} clock=CLOCK_MONOTONIC")
    if measured != expected:
        return f"observation was {measured!r}, expected {expected!r}"
    return ""


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="pelt-fractional-fixture-") as work:
        root = Path(work)
        home = root / "home"
        home.mkdir()
        mismatch = check_fractional_clock(root, {"HOME": str(home), "SHELL": "/bin/sh",
                                                 "PATH": "/usr/bin:/bin", "LC_ALL": "C", "TZ": "UTC"})
        print(f"FAIL {ROW}: {mismatch}" if mismatch else f"PASS {ROW}")
        raise SystemExit(bool(mismatch))
