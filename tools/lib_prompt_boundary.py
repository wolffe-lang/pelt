"""Owned-PTY witnesses for the first key and the editor prompt anchor."""

import errno
import fcntl
import os
from pathlib import Path
import pty
import re
import select
import signal
import struct
import subprocess
import termios
import time

import lib_session as ls
from lib_shadow import Shell


HOST = 'peltprobe'
ECHO_PROMPT = re.compile(rb'@peltprobe ~(?:\x1b\[0m)?[#>] ')
RESULT = b'\x1eEXEC_OK\x1f'
COMMAND_END = b'\x1eCOMMAND_END\x1f'
BELL = b'\x07'


def echo_trial(binary, home, later):
    master, slave = pty.openpty()
    fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack('HHHH', 24, 80, 0, 0))
    history = home / 'history'
    history.write_bytes(b'')
    env = {'HOME': str(home), 'SHELL': '/bin/sh', 'TERM': 'linux', 'LC_ALL': 'C',
           'PATH': '/usr/bin:/bin', 'HOSTNAME': HOST, 'HISTFILE': str(history)}
    child = None
    try:
        child = subprocess.Popen([str(binary), '-i', '+m'], cwd=home, env=env,
                                 stdin=slave, stdout=slave, stderr=slave,
                                 start_new_session=True, preexec_fn=ls._ctty)
        os.close(slave)
        slave = None
        screen = ls.Screen()
        data = bytearray()
        at = None
        raw_at_key = None
        seek = 0

        def pump(wait, inject=False):
            nonlocal at, raw_at_key
            if not select.select([master], [], [], wait)[0]:
                return False
            try:
                chunk = os.read(master, 4096)
            except OSError as exc:
                if exc.errno == errno.EIO:
                    return False
                raise
            if not chunk:
                return False
            old = len(data)
            data.extend(chunk)
            m = ECHO_PROMPT.search(data, max(seek, old - 40))
            if m is not None and at is None:
                at = m.end()
                if inject:
                    # Type before doing terminal modelling or checking modes.
                    os.write(master, b'p')
                    raw_at_key = not termios.tcgetattr(master)[3] & termios.ECHO
            screen.feed(chunk)
            if screen.reply:
                os.write(master, screen.reply)
                screen.reply = b''
            return True

        def wait_for(predicate, *, inject=False, seconds=3):
            end = time.monotonic() + seconds
            while not predicate():
                if time.monotonic() >= end or child.poll() is not None:
                    return False
                pump(0.025, inject)
            return True

        if not wait_for(lambda: at is not None, inject=not later):
            raise AssertionError(f'no first prompt: {bytes(data)!r}')
        if later:
            if not wait_for(lambda: not termios.tcgetattr(master)[3] & termios.ICANON):
                raise AssertionError(f'first prompt did not enter raw mode: {bytes(data)!r}')
            seek = len(data)
            at = None
            os.write(master, b':\r')
            if not wait_for(lambda: at is not None, inject=True):
                raise AssertionError(f'no later prompt: {bytes(data)!r}')
        if not wait_for(lambda: not termios.tcgetattr(master)[3] & termios.ICANON):
            raise AssertionError(f'editor did not enter raw mode: {bytes(data)!r}')
        # Ctrl-G rings the friendly editor's bell without changing the
        # buffer. Its output follows the preceding key's draw, even if
        # the shell or terminal was descheduled after painting the prompt.
        before_bell = len(data)
        os.write(master, BELL)
        if not wait_for(lambda: BELL in data[before_bell:]):
            raise AssertionError(f'no first-key acknowledgement: {bytes(data)!r}')
        # Stop at the actual cursor: suggestions to its right are not echo.
        shown = ''.join(screen.grid[screen.r][:screen.c]).rstrip()
        suffix = re.search(r'[#>](?: (p*))?$', shown)
        copies = len(suffix.group(1) or '') if suffix else -1
        # The second command completes even if the first key was lost
        # and the shell ran `rintf`. That must count as zero executions.
        os.write(master, b"rintf '\\036EXEC_OK\\037\\n'; printf '\\036COMMAND_END\\037\\n'\r")
        finished = wait_for(lambda: COMMAND_END in data)
        ran_once = finished and data.count(RESULT) == 1 and data.count(COMMAND_END) == 1
        os.write(master, b'exit 0\r')
        end = time.monotonic() + 3
        while child.poll() is None and time.monotonic() < end:
            pump(0.01)
        if child.returncode != 0:
            raise AssertionError(f'child exit={child.returncode}, output={bytes(data)!r}')
        return copies, raw_at_key, ran_once, shown
    finally:
        if child is not None and child.poll() is None:
            os.kill(child.pid, signal.SIGKILL)
            child.wait()
        if slave is not None:
            os.close(slave)
        os.close(master)


CPR = b'\x1b[6n'
MARK = b'\x1e'
PROMPT = b'$ '


def geometry_trial(binary, home, cols, payload, *, term="xterm", resize=None):
    dumb = term == "dumb"
    target = resize or cols
    r = w = None
    if resize:
        gate = home / 'gate'
        os.mkfifo(gate)
        r = os.open(gate, os.O_RDONLY | os.O_NONBLOCK)
        w = os.open(gate, os.O_WRONLY | os.O_NONBLOCK)
    sh = Shell(binary, home, tty_out=True, cols=cols, env_overrides={
        'SHELL': '/bin/sh', 'COLUMNS': None, 'TERM': term,
    })
    try:
        old_n = len(sh.data['tty'])
        # Octal escapes permit raw bytes and prevent echo from matching MARK.
        encoded = b''.join(b'\\%03o' % x for x in MARK + payload)
        command = b"printf '" + encoded + b"'"
        if resize:
            command += b'; IFS= read -r release <gate'
        sh.type(command + b'\r')
        if resize:
            sh.until(lambda: MARK + payload in sh.data['tty'][old_n:])
            fcntl.ioctl(sh.master, termios.TIOCSWINSZ, struct.pack('HHHH', 24, target, 0, 0))
            sh.screen.resize(target, 24)
            os.write(w, b'go\n')
        sh.until(lambda: PROMPT in sh.data['tty'][old_n:].partition(MARK)[2])
        turn = sh.data['tty'][old_n:].partition(MARK)[2]
        first, seen, _ = turn.partition(PROMPT)
        shown = [line[2:] for line in sh.screen.snapshot(0)[:-1]]
        text = payload.decode('utf-8').rstrip('\n')
        # In a one-column terminal only '$' of the prompt is visible.
        prompt_line = '$'
        last = [line for line in shown if line][-2:]
        pad = b'' if dumb else b' ' * target + b'\r\x1b[K'
        got = first[len(payload):] if first.startswith(payload) else first
        byte_ok = bool(seen) and CPR not in sh.data['tty'] and got == pad
        if dumb:
            screen_ok = bool(last) and last[-1] == text + prompt_line
        elif text:
            screen_ok = last == [text, prompt_line]
        else:
            # After the command's Enter this byte stream starts at column
            # zero. A full row of spaces plus CR must not add a blank row.
            copy_screen = ls.Screen(target)
            copy_screen.feed(got + PROMPT)
            screen_ok = (bool(last) and last[-1] == prompt_line and
                         copy_screen.snapshot(0) == ['| $', 'cursor 0 2'])
        return byte_ok and screen_ok, f'padding={got!r} bytes={len(got)} rows={last!r}'
    finally:
        sh.close()
        if resize:
            os.close(w)
            os.close(r)


def split_arrow(binary, home):
    sh = Shell(binary, home, tty_out=True, cols=80, env_overrides={
        'SHELL': '/bin/sh', 'COLUMNS': None, 'TERM': 'xterm',
    })
    try:
        old = len(sh.data['tty'])
        sh.type(b"printf '<%s>\\n' ac")
        sh.until(lambda: b"' ac" in sh.data['tty'][old:])
        sh.type(b'\x1b')
        until = time.monotonic() + 0.4
        while time.monotonic() < until:
            sh.pump(0.01)
        sh.type(b'[Db\r')
        sh.until(lambda: PROMPT in sh.data['tty'][old:])
        raw = sh.data['tty'][old:]
        return b'\r\n<abc>\r\n' in raw, repr(raw)
    finally:
        sh.close()



def drawn_typeahead(binary, home):
    gate = home / 'gate'
    os.mkfifo(gate)
    r = os.open(gate, os.O_RDONLY | os.O_NONBLOCK)
    w = os.open(gate, os.O_WRONLY | os.O_NONBLOCK)
    sh = Shell(binary, home, tty_out=True, cols=80, env_overrides={
        'SHELL': '/bin/sh', 'TERM': 'linux',
    })
    try:
        sh.type(b"printf '\\036READY\\037\\n'; IFS= read -r release <gate\r")
        sh.until(lambda: b'\x1eREADY\x1f' in sh.data['tty'])
        names = ('first', 'second', 'third')
        lines = [f"printf '\\036{name}\\037\\n'".encode() for name in names]
        sh.type(b'\r'.join(lines) + b'\r')
        os.write(w, b'go\n')
        outputs = [b'\x1e' + name.encode() + b'\x1f' for name in names]
        sh.until(lambda: all(x in sh.data['tty'] for x in outputs))
        raw = sh.data['tty']
        found = [raw.count(x) for x in outputs]
        ordered = [raw.index(x) for x in outputs]
        # Cooked echo while the command owned the tty is allowed, but
        # each edited prompt must paint exactly one copy of its command.
        shown = [''.join(row).rstrip() for row in sh.screen.grid]
        drawn = [shown.count('$ ' + line.decode()) for line in lines]
        return (found == drawn == [1, 1, 1] and ordered == sorted(ordered),
                f'outputs={found}, drawn={drawn}, order={ordered}')
    finally:
        sh.close()
        os.close(w)
        os.close(r)


def scenarios():
    return ("prompt-key-first", "prompt-key-later", "prompt-typeahead-draw", "geometry-empty", "geometry-one-glyph",
            "geometry-full", "geometry-wide", "geometry-resize", "geometry-width-one",
            "geometry-width-two", "geometry-width-three", "geometry-linux",
            "geometry-dumb", "geometry-split-arrow")


def scenario(binary, home, name):
    home = Path(home) / name
    home.mkdir()
    if name.startswith("prompt-key-"):
        hist = {}
        exact_commands = 0
        enabled_echo = 0
        example = ""
        for _ in range(200):
            n, raw, ran, shown = echo_trial(binary, home, name == "prompt-key-later")
            hist[n] = hist.get(n, 0) + 1
            exact_commands += ran
            enabled_echo += not raw
            if n != 1 and not example:
                example = shown
        return (hist == {1: 200} and exact_commands == 200 and enabled_echo == 0,
                f"copies={hist}, system-echo={enabled_echo}, commands={exact_commands}, example={example!r}")
    if name == "prompt-typeahead-draw":
        return drawn_typeahead(binary, home)
    if name == "geometry-split-arrow":
        return split_arrow(binary, home)
    args, options = {
        "geometry-empty": ((12, b""), {}),
        "geometry-one-glyph": ((12, b"x"), {}),
        "geometry-full": ((8, b"12345678"), {}),
        "geometry-wide": ((8, "123456界".encode()), {}),
        "geometry-resize": ((12, b"123"), {"resize": 4}),
        "geometry-width-one": ((1, b"x"), {}),
        "geometry-width-two": ((2, b"x"), {}),
        "geometry-width-three": ((3, b"x"), {}),
        "geometry-linux": ((12, b"x"), {"term": "linux"}),
        "geometry-dumb": ((12, b"x"), {"term": "dumb"}),
    }[name]
    return geometry_trial(binary, home, *args, **options)
