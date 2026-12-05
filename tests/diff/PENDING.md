# Pending differential cases

Every case here has its expectation recorded from dash like any other,
RUNS on every `tools/difftest` pass, and is reported as `PEND-ok` or
`PEND-fail`; it does not decide the exit status. `tools/difftest` fails
any case marked `pending=` in its `.meta` that is not named below, so
nothing is skipped silently. A case leaves this list in the commit that
makes it pass.

| primitive pelt waits on | where it comes from | cases |
|---|---|---|
| **user database** — `~login` | no `getpwnam` surface in wolf 0.2.27; not filed until a change needs it beyond this case | `tilde/user` |
| **lineno-arith** — a bare `LINENO` in arithmetic | `$((LINENO))` reads 0, where `$LINENO` gives the line (pelt#177). The fix is written; at the current toolchain pin it changes how the release build packs the arithmetic evaluator into compile units, so it waits for a pin that keeps hot call cycles in one unit (wolf-lang#1253) | `arith/lineno_bare`, `param/lineno_arith_function`, `param/lineno_assigned` |
| **call-depth** — a shell function, `eval` or `.` recursion as deep as dash and bash --posix take it | pelt keeps about 6.5 KB of native stack a call level on the release tier and about 57 KB on the native tier, so at an 8 MiB stack it ends near 1,200 function levels (release, with the runtime's stack-overflow report) or 144 (native, often by SIGSEGV, wolf-lang#1280), where the oracle image's dash completes 10,671 and bash 5,230. The rows fix the stack at 8 MiB themselves (pelt#184) | `func/depth_deep`, `builtin/eval_depth_deep`, `builtin/dot_depth_deep` |
| **lineno-unset** — LINENO after `unset LINENO` | dash and bash --posix treat it as an ordinary unset variable; pelt keeps expanding `$LINENO` to the line. A fix needs one more bit of shell state (pelt#185) | `param/lineno_unset` |
| **lineno-word-lines** — LINENO in a command of assignments only whose word runs onto a later line | dash and bash --posix give the later line; pelt gives the first (pelt#186) | `param/lineno_assign_only` |

<!-- census:begin -->
## The census cases (sh06)

Cases named `c_*` were written by the clause census (`docs/CENSUS.md`,
`tests/census/clauses.tsv`). The ones pelt does not answer as POSIX.1-2024
requires are pending here, by what they wait on. "P01"… and "W01"… are
the issue texts in the sh06 report (`notes/sh06-the-census.md`).

| waits on | what is missing | whose work | cases |
|---|---|---|---|
| **host-dir-size** | nothing pelt lacks: the case's `-s` row asks whether an empty directory has a size, which POSIX leaves to the file system. The oracle image runs each case in a tmpfs, where an empty directory has a size, as it has on ext4 (the Linux runners) and APFS (macOS), so pelt passes there; on btrfs an empty directory has none, and pelt's answer differs (PEND-fail) | the file system the case runs on | `test/c_files` |
| **printf-hex-float** | `printf '%a'` (hexadecimal floating output): pelt has none. dash 0.5.13.4 and `bash --posix` agree on a binary64 conversion (`1` is `0x1p+0`); plain bash, outside POSIX mode, converts with a `long double` (`0x8p-3` on x86-64) | pelt, a later change (pelt#97); counted in the census as printf/8 pending | `printf/c_hex_float` |
| **printf-numbered** | `printf '%2$s'` (new in POSIX.1-2024; neither oracle has it) | not counted in the census | `printf/c_numbered` |
| **arith-increment** | `$((++x))`: dash reads two unary pluses, pelt refuses it (`++` is optional in POSIX) | pelt, a ruling (R4); not counted in the census | `arith/c_incr_optional` |
| **special-name-function** | a function named after a special built-in is accepted (dash refuses; unspecified by POSIX) | not counted in the census | `simple/c_special_not_shadowed` |
| **ulimit** | `ulimit` | wolf-lang: no `getrlimit`/`setrlimit` surface (W02) | `ulimit/c_bad`, `ulimit/c_enforced`, `ulimit/c_file_size`, `ulimit/c_resources` |
| **uid** | `test -O`, `test -G` | wolf-lang#633 | `test/c_owner` |
| **non-utf8-bytes** | a byte that is not UTF-8 (`a\377b` from a command substitution, `$'\377'`, `$'\xff'`) cannot be a word: a pelt word is a `str` from expansion to the argv, and `os_spawn_fds`/`os_exec` take `List[str]` (UTF-8 by type). A substitution's byte reaches a program as `?`; since sh26 a `$'…'` that yields one is refused as an expansion error (R-sh26-6), never written as `?`. Valid UTF-8 passes unchanged everywhere since sh07 (`quote/utf8_bytes`, `quote/ds_split_utf8`) | wolf-lang W06 (byte strings), #687, #912; pelt#20, pelt#65 | `quote/c_s_high_bytes`, `quote/c_ds_octal_high`, `quote/c_ds_hex_high` |
| **user database** | `~login` | wolf-lang: no `getpwnam` surface (W04) | `tilde/c_user_root` |
<!-- census:end -->

**No case, named:**

- `kill 0`, `kill -- -N` (a process group) and `kill -1`: since sh18
  sent through `os_signal_send_group` and `os_signal_send_all`. No case
  here, under the oracle or pelt: `kill 0` and `kill -1` would signal
  the harness's own group or every process the user may signal; a
  group a session made is signalled in the session corpus instead
  (`c_jc_kill_group`).
- `kill` and `trap` for a signal POSIX does not name (linux's `IO`,
  `PWR`, `STKFLT`, 16, the real-time signals, by name or number): wolf
  has a meaning for the signals POSIX names and no other, so pelt
  refuses these (status 2 from `kill`, 1 from `trap`) where dash takes
  them. `kill -l` lists the 28 names wolf has.
- A job id (sh18): a job's number is the lowest one free, as dash's;
  `%name` and `%?text` match the job's command text, which with job
  control off is empty, as dash's (black-box: s02), so they name no job
  in a script.

**Cleared by sh33 (wolf 0.2.35):** `printf/c_floats`: `%e`, `%f`, `%g`
and their uppercase forms, with binary64 parsing, half-even rounding,
flags, precision and field width. The original expected bytes are unchanged.

**Cleared by sh26 (the corners, wolf 0.2.35):** `builtin/c_special_error_command`
(a special built-in's error through `command` is the command's failure),
`builtin/c_export_invalid` and `printf/c_usage` (`--` ends the options),
`builtin/c_exit_in_trap_status` (`exit` in an `EXIT` trap keeps the
status the shell was leaving with), `builtin/c_readonly_p` (an unset
readonly is listed), `cd/c_pwd_from_env` (`PWD` from the environment when
it names the directory), `signal/c_trap_p` (`trap -p`), `option/c_ps4`
(`PS4` expanded), `option/c_xtrace_forms` (an assignment-only command
traced), `option/c_verbose` and `option/c_verbose_stderr` (`set -v`
writes a script's input as it is read, pelt#6), and
`simple/c_enoexec_binary` (rewritten for R-sh26-1: a file the kernel
refuses is handed to `/bin/sh` as dash hands it, so the case compares
with `/bin/sh`'s own answer on every host).

**Cleared by sh20 (wolf 0.2.34), the fork:** `builtin/c_s_dot_special_file`,
`env/c_subshell_concurrent`, `pending/subshell_signal` (now
`signal/subshell_signal`), `pipe/c_concurrent_stages`,
`pipe/c_shell_producer_ends`, `redir/c_s_cmdsub_fd_pipeline`,
`signal/c_subshell_trap_reset`, `signal/c_trap_ignore_pipe`,
`wait/c_subshell`: a subshell, a command substitution, a list after `&`
and a pipeline stage pelt runs itself are processes (`os_fork`,
`src/sh/fork.lu`), each with its traps back at the default and its own
descriptors and (empty) job table. And `signal/c_trap_cmdsub_shows_parent`:
a substitution that is one `trap` command alone keeps the shell's traps
(XCU `trap`, as dash's). The two named here with no case have one now:
the endless producer (`pipe/endless_producer`) and `exec` in a subshell
(`exec/exec_replaces_subshell`). On a host that does not fork (the
checked machine: `unsupported`, ruling #95 R4 C) every one of these
shapes still runs in process, to its end.

**Cleared by sh18 (wolf 0.2.32), job control:** `jobsctl/c_jobs_script`
(`jobs`, `-p`), `jobsctl/c_fg_bg_no_monitor`, `jobsctl/c_monitor_script_pgid`
(`set -m`: a group per job), `option/c_long_names` (`b` in `$-`), and the
two interruptible waits, `pending/wait_interrupted` (now
`signal/wait_interrupted`) and `signal/c_wait_interrupted_term`: `wait`
polls the children (`os_wait_poll`) and parks in `os_signal_wait` on
`CHILD` and the trapped signals, so a trapped signal cuts it short with
`128 + N`. `c_wait_interrupted_term`'s sender is `( … ) &`, which until
sh20 pelt ran in process to its end before `wait`, so the answer was
dash's by another order; since sh20 it is a process and the order is
dash's too.

**Cleared by sh14 (wolf 0.2.29), `kill`:** `kill/c_bad`,
`kill/c_job_id`, `kill/c_list`, `kill/c_send` and `wait/c_job_id`.
`kill` is a built-in on `os_signal_send` and `os_signal_number`, and
`kill` and `wait` take a job id.

**Cleared by sh14 (wolf 0.2.29), ignored at start:**
`signal/c_ignored_on_entry`. pelt reads the set of signals it was
started ignoring (`os_signal_ignored`) and neither traps nor resets
them; `tools/signal-witness` asks it from outside (the corpus harness
starts every case with the defaults).

**Cleared by sh14 (wolf 0.2.29), the signals:** `pending/trap_usr1`
and `pending/trap_ignore_usr1` (now under `signal/`),
`signal/c_trap_abrt_number`, `signal/c_trap_alrm`, `signal/c_trap_pipe`,
`signal/c_trap_usr1_self`, `signal/c_trap_winch_cont`: wolf has a
meaning for every signal POSIX names (`[os.signal.set]`, s232), and
`trap` catches, ignores and resets the twenty a program may hear.

**Cleared by sh14 (wolf 0.2.29):** `pending/pid` (now `param/pid`),
`pending/exec_pid` (now `exec/exec_pid`), `param/c_pid_is_real`,
`param/c_pid_subshell` and `env/c_ppid`: `$$` is `os_pid` and `PPID` is
`os_ppid` on every host, where `$$` was read from `/proc` on linux
alone.

**Cleared by sh05 (wolf 0.2.27):** `pending/unset_env` (now
`env/unset_var`: `env_unset`) and `pending/signal_status` (now
`signal/child_term`: `os_wait_status`). `$!` is a process id
(`os_proc_pid`), so `kill $!` reaches the job.

**Cleared by sh03 (H2, wolf 0.2.26):** the fifteen cases that waited on
s215's descriptor builtins — `pipe/pipeline_status`, `control/pipeline`,
`redir/redirect_out`, `redir/redirect_err`, `redir/heredoc`,
`builtin/dot`, `builtin/times`, `func/unset_f`, `tilde/middle`,
`cmdsub/external`, `control/async_list`, `jobs/background`,
`builtin/cd`, `cd/cd_subshell`, `simple/child_stdin` (the ones that
were under `pending/` moved to their subjects' areas).
