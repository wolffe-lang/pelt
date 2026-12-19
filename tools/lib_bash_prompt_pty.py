"""Pinned Bash prompt-hook sessions. Compare stdout at real PTY prompt boundaries."""
import errno
import fcntl
import json
import os
from pathlib import Path
import pty
import re
import select
import struct
import subprocess
import tempfile
import termios
import time

from lib_bash_oracle import Refused, clean_environment, sha256

PROMPTS = {"primary": b"__PC_PRIMARY__> ", "continuation": b"__PC_CONTINUE__> "}
PROMPT_RE = re.compile(b"|".join(re.escape(mark) for mark in PROMPTS.values()))
NAMES = {mark: name for name, mark in PROMPTS.items()}
IDS = {
    "prompt-command-first", "prompt-command-chain", "prompt-command-status",
    "prompt-command-continuation", "prompt-command-reconfigure", "prompt-command-cwd",
}
STEP_SECONDS = 5
SESSION_SECONDS = 18
BYTE_CAP = 65536


def load_cases(path):
    spec = json.loads(path.read_text(encoding="utf-8"))
    cases = spec.get("cases", [])
    if (spec.get("schema") != 1 or len(cases) != len(IDS) or
            {case.get("id") for case in cases} != IDS):
        raise Refused("incorrect prompt-command case inventory")
    for case in cases:
        if (set(case) != {"id", "seed", "steps"} or
                not 1 <= len(case["steps"]) <= 6 or
                (case["seed"] is not None and (case["id"] != "prompt-command-first" or
                                              not isinstance(case["seed"], str)))):
            raise Refused(f"bad prompt case {case}")
        for step in case["steps"]:
            if (set(step) != {"send", "prompt"} or step["prompt"] not in PROMPTS or
                    not step["send"].isascii() or not 1 <= len(step["send"]) <= 512 or
                    any(ord(c) < 32 or ord(c) >= 127 for c in step["send"]) or
                    any(mark in step["send"].encode("ascii") for mark in NAMES)):
                raise Refused(f"bad prompt step {step}")
    return cases


def child_terminal():
    fcntl.ioctl(0, termios.TIOCSCTTY, 0)


class Transcript:
    def __init__(self):
        self.output = bytearray()
        self.tty = bytearray()
        self.cursor = 0
        self.frames = []

    def append(self, channel, part):
        target = self.tty if channel == "tty" else self.output
        target.extend(part)
        if len(target) > BYTE_CAP:
            raise Refused(f"prompt {channel} exceeded {BYTE_CAP} bytes")

    def match(self, wanted):
        found = PROMPT_RE.search(self.tty, self.cursor)
        if found is None:
            return False
        got = NAMES[found.group(0)]
        if got != wanted:
            raise Refused(f"wrong prompt: saw {got}, expected {wanted}")
        self.cursor = found.end()
        return True

    def note(self, name):
        self.frames.append({"prompt": name, "stdout_through_prompt_hex": self.output.hex()})


def parser_controls():
    # No shell involved: split marker, two distinct boundaries, and a
    # secondary prompt cannot masquerade as the primary prompt.
    record = Transcript()
    record.append("tty", b"echo\r\n__PC_PRI")
    if record.match("primary"):
        raise Refused("partial marker counted as a prompt")
    record.append("stdout", b"HOOK:synthetic\n")
    record.append("tty", b"MARY__> ")
    if not record.match("primary"):
        raise Refused("complete marker was not recognized")
    record.note("primary")
    record.append("tty", PROMPTS["continuation"])
    try:
        record.match("primary")
    except Refused:
        pass
    else:
        raise Refused("wrong-prompt plant was accepted")
    if not record.match("continuation") or record.match("continuation"):
        raise Refused("continuation was missed or counted twice")
    if record.frames != [{"prompt": "primary", "stdout_through_prompt_hex": b"HOOK:synthetic\n".hex()}]:
        raise Refused("wrong stdout copied at boundary")


def run_session(argv, work, env, steps):
    """Observe known primary/continuation prompts; no timing in comparison bytes."""
    master, slave = pty.openpty()
    record = Transcript()
    started = time.monotonic()
    try:
        fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 100, 0, 0))
        with subprocess.Popen(argv, stdin=slave, stderr=slave, stdout=subprocess.PIPE,
                              cwd=work, env=env, start_new_session=True,
                              preexec_fn=child_terminal) as child:
            os.close(slave)
            slave = -1
            stdout = child.stdout.fileno()
            fds = {master: "tty", stdout: "stdout"}
            os.set_blocking(master, False)
            os.set_blocking(stdout, False)

            def consume(fd):
                while fd in fds:
                    try:
                        part = os.read(fd, 4096)
                    except BlockingIOError:
                        return
                    except OSError as error:
                        if fd != master or error.errno != errno.EIO:
                            raise
                        part = b""
                    if not part:
                        del fds[fd]
                        return
                    record.append(fds[fd], part)

            def pump(delay):
                readable, _, _ = select.select(list(fds), [], [], delay)
                # Drain stdout once more after the observed prompt; the hook
                # writes to the pipe before the shell writes the prompt to tty.
                for fd in readable:
                    consume(fd)

            def until_prompt(wanted):
                deadline = min(started + SESSION_SECONDS, time.monotonic() + STEP_SECONDS)
                while time.monotonic() < deadline:
                    if record.match(wanted):
                        consume(stdout)
                        record.note(wanted)
                        return
                    if master not in fds:
                        break
                    pump(max(0, min(0.1, deadline - time.monotonic())))
                raise Refused(f"missing {wanted} prompt; tty tail={bytes(record.tty[-256:])!r}")

            def send(text):
                data = text.encode("ascii") + b"\r"
                if os.write(master, data) != len(data):
                    raise Refused("short write to owned PTY")

            try:
                until_prompt("primary")
                for step in steps:
                    send(step["send"])
                    until_prompt(step["prompt"])
                send("exit 0")
                deadline = min(started + SESSION_SECONDS, time.monotonic() + STEP_SECONDS)
                while child.poll() is None and time.monotonic() < deadline:
                    pump(max(0, min(0.1, deadline - time.monotonic())))
                if child.poll() is None:
                    raise Refused("interactive child failed to exit")
                for fd in tuple(fds):
                    consume(fd)
            finally:
                if child.poll() is None:
                    child.kill()  # only the child started and owned above
                    child.wait(timeout=2)
            if child.returncode != 0 or PROMPT_RE.search(record.tty, record.cursor):
                raise Refused(f"unexpected child exit or extra prompt: {child.returncode}")
    finally:
        os.close(master)
        if slave >= 0:
            os.close(slave)
    return {"frames": record.frames, "status": child.returncode,
            "stdout_hex": record.output.hex(), "tty_hex": record.tty.hex()}


def session_in_scratch(argv, case, scratch):
    with tempfile.TemporaryDirectory(prefix="prompt-command-", dir=scratch) as tmp:
        root = Path(tmp).resolve()
        home, work = root / "home", root / "work"
        home.mkdir(mode=0o700)
        work.mkdir(mode=0o700)
        (work / "child").mkdir()
        env = clean_environment(home)
        env.update(TERM="dumb", PS1=PROMPTS["primary"].decode(), PS2=PROMPTS["continuation"].decode())
        if case.get("seed") is not None:
            env["PROMPT_COMMAND"] = case["seed"]
        return run_session(argv, work, env, case["steps"])


def record_prompt_cases(data, command, scratch):
    path = data / "prompt-command/cases.json"
    parser_controls()
    mode = {"steps": [{"send": "case $- in *i*) printf 'MODE:interactive\\n';; esac; if shopt -qo posix; then printf 'MODE:posix\\n'; fi",
                       "prompt": "primary"}]}
    outcome = session_in_scratch([*command, "-i"], mode, scratch)
    if bytes.fromhex(outcome["stdout_hex"]) != b"MODE:interactive\n":
        raise Refused("not interactive default-mode Bash on the PTY")
    recorded = {}
    for case in load_cases(path):
        result = session_in_scratch([*command, "-i"], case, scratch)
        if not any(line.startswith(b"HOOK:") for line in bytes.fromhex(result["stdout_hex"]).splitlines()):
            raise Refused(f"no hook witness for {case['id']}")
        recorded[case["id"]] = result
    return {"prompt_pty_cases_sha256": sha256(path), "prompt_pty_mode": outcome,
            "prompt_pty_recorded": recorded}
