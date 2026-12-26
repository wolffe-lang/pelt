"""One-shot owned FIFO producer and bounded case synchronization."""
from pathlib import Path
import sys
import time

FIRST = {"full": b" line\\path\r\n", "empty": b"", "partial": b"chunk\\path \r",
         "resume": b"first ", "eof": b"tail\\path", "later": b""}
LAST = {"resume": b"second\n", "later": b"arrived\n"}


def await_marker(name):
    path = Path(name)
    deadline = time.monotonic() + 3
    while not path.exists():
        if time.monotonic() >= deadline:
            raise TimeoutError(f"missing {name} marker")
        time.sleep(0.005)


def main(which):
    if which == "await-ready":
        await_marker("writer-ready")
    elif which == "begin-clock":
        Path("before-read").write_text(str(time.monotonic_ns()), encoding="ascii")
    elif which == "check-clock":
        elapsed = time.monotonic_ns() - int(Path("before-read").read_text(encoding="ascii"))
        # Report the coarse window separately from the recorded stdout.
        low, high = 210_000_000, 2_400_000_000
        measured = f"elapsed_ns={elapsed} requested_ns=350000000 expected_min_ns={low} expected_max_ns={high}"
        with Path("read-t-clock-observation").open("w", encoding="ascii") as observation:
            print(measured, file=observation)
        if not low <= elapsed <= high:
            raise ValueError(f"fractional read outside its coarse deadline window: {measured}")
        print("fractional deadline observed")
    else:
        with open("data.fifo", "wb", buffering=0) as output:
            output.write(FIRST[which])
            if which != "eof":
                Path("writer-ready").touch()
                await_marker("release-writer")
                output.write(LAST.get(which, b""))
        if which == "eof":
            Path("writer-ready").touch()


if __name__ == "__main__":
    main(sys.argv[1])
