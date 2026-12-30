# pelt

A POSIX shell written in [wolf](https://github.com/wolffe-lang/wolf-lang).
pelt is `/bin/sh` on [PAX](https://github.com/wolffe-lang/pax) and an
ordinary program on Linux and macOS.

It targets the POSIX.1-2024 Shell Command Language first; anything of
its own comes after that is complete. Every behaviour is recorded from
`dash` (the oracle of record) and checked against `bash --posix`, and no
shell's source is ever read: pelt is clean-room, black-box only.

## Install 0.2.0

Release preparation targets macOS arm64 (`aarch64-apple-darwin`) and Linux
x86-64 (`x86_64-unknown-linux-gnu`). A release workflow creates a **draft**;
these instructions apply only once `v0.2.0` has been published on the
[release page](https://github.com/wolffe-lang/pelt/releases).
Other platforms have no prebuilt archive in this release.

Download `pelt-0.2.0-TARGET.tar.gz` and its `.sha256` sidecar into an empty
directory, replacing `TARGET` with your platform above. Before unpacking, run:

```sh
# Linux:
sha256sum -c pelt-0.2.0-TARGET.tar.gz.sha256
# macOS:
shasum -a 256 -c pelt-0.2.0-TARGET.tar.gz.sha256
tar -xzf pelt-0.2.0-TARGET.tar.gz
cd pelt-0.2.0-TARGET
./pelt --version
```

The archive contains the executables, license, documentation, toolchain pins
and `BUILD.json` provenance. Keep it outside system directories and add its
absolute directory to your PATH if desired. Checksums detect altered bytes;
they do not replace a trusted download channel or constitute signed releases.
Homebrew and AUR recipes are prepared separately after published hashes are
known; preparation does not imply that either package is already available.

Do not replace your system shell to try this preview. `pelt --version` prints
`pelt 0.2.0`; invoke the archived executable directly for shell commands.


## Status at a glance

| measure | where it stands |
|---|---|
| POSIX.1-2024 XCU chapter 2 and the built-ins' pages, testable statements met | 532 of 548 (`tools/clause-census`; the table and the misses in [`docs/CENSUS.md`](docs/CENSUS.md)) |
| recorded differential corpus against dash | 1,142 cases: 1,122 required to pass and 20 run as pending on a named primitive (`tests/diff/`) |
| typed sessions through a pseudo-terminal | 605 recorded expectations, none pending; POSIX sessions compare against dash (pelt invoked as `sh` there, so friendly is off), editor keys against recorded references and pelt-owned screens (`tests/session/`) |
| real `sh` scripts that run as under dash | 78 of 80, the other two not pelt's to change (`tools/script-census`: configure, automake and libtool helpers, git's test library, Debian and Alpine package and init scripts): `configure-sed` prints a timestamp resolution it measures from the shell's own speed, a coin that flips for dash itself and is counted apart, and `pfetch`'s memory line differs between dash's own runs |
| memory per command at a prompt or in a loop | almost nothing (`tools/loop-rss`, `tools/shape-rss`) |
| toolchain | wolf 0.2.49 and lupin 0.1.64, pinned by digest in `wolf-toolchain.toml` |

The two documents behind the numbers: [`docs/CENSUS.md`](docs/CENSUS.md)
measures what pelt lacks (POSIX clause by clause, real scripts, the
prompt, speed) and [`docs/PLAN.md`](docs/PLAN.md) says what comes next
and what each piece needs from wolf or PAX. Trunk's changes are in
[`docs/CHANGELOG.md`](docs/CHANGELOG.md).

## Try it

On PAX, pelt is already the shell: boot the image and you are at its
prompt. Elsewhere, build it from source with the pinned compiler
(binary release preparation is described below):

```sh
tools/fetch-toolchain      # the pinned wolf and lupin, fetched by digest
tools/build                # target/native/pelt and target/release/pelt
target/release/pelt        # a prompt
target/release/pelt -c 'for f in *; do echo "$f"; done'
target/release/pelt script.sh
```

`tools/build --static` links the release tier with `cc -static`, the
shape PAX runs as pid 1. Every build denies warnings.

## What works

**The language.** `pelt -c 'string'`, `pelt script` and the prompt
parse the whole POSIX grammar: simple and compound commands, functions,
every expansion (parameters, arithmetic, command substitution, word
splitting, pathname expansion, quoting, `$'…'`), aliases, and the
special built-ins. `sh -ec 'string'` and its kin read their options as
dash does.

**Redirections and pipelines.** `<`, `>`, `>>`, `<>`, `>|`, `n>&m`,
`n<&m`, `n>&-` and here-documents; pipelines, with `set -o pipefail`
for the rightmost failure; `&`, `wait`, `$!`, and command substitutions
that run programs.

**Built-ins.** `printf` includes `%e`, `%f`, `%g` (uppercase too),
with binary64 operands, half-even rounding, flags, width and precision.
`set -n` suppresses later execution within the current command tree while
continuing syntax checks; `set +o` restores `monitor` and `nolog` as well.
`cd`, `pwd`, `echo`, `printf`, `test`, `read` (`-d`),
`getopts`, `umask` (octal and symbolic, `-S`), `trap`, `kill` (`-s`,
`-signal`, `-0`, `-l`, job ids, a process group), `type`, `command`
(`-v`, `-V`, `-p`), `hash` (a utility once found is remembered until
`PATH` changes), `alias`/`unalias`, `fc`, `jobs`, `fg`, `bg`, `disown`
(`-h`, `-a`, `-r`, as bash's), `exec`
(which replaces the shell in the same process), and the rest of the
special built-ins.

**Signals and processes.** `trap` catches, ignores and resets every
signal POSIX lets a program catch, by name or by the host's number, and
leaves alone a signal the shell was started ignoring; a child a signal
ended answers 128+N; `$$`, `PPID` and `$!` are real process ids on every
host; a child's environment is exactly the exported variables. A
subshell `( … )`, a command substitution, a list after `&` and every
pipeline stage pelt runs itself (a function, a compound command, a
built-in) are processes of their own (wolf 0.2.34's `os_fork`), as
dash's are: the stages of a pipeline run together, a producer ends when
its reader leaves, the child starts with caught traps back at the
default, and a subshell's own redirections are its process's. A script
reaps the jobs it never waits for as the next one starts, so a loop of
`cmd &` does not fill the process table.

**The prompt.** Interactive when standard input and standard error are
terminals (`pelt`, `pelt -i`, `pelt -s`): `PS1` and `PS2`, Ctrl-C ends
the program it is waiting for or the loop it is running and the prompt
comes back, Ctrl-D ends the shell (unless `set -o ignoreeof`), and
`MAIL`, `MAILPATH` and `MAILCHECK` tell of new mail before the
prompt. The line editor has emacs keys and
`set -o vi`, takes the window's width from the terminal and redraws on a
resize, honours the erase, kill, interrupt, end-of-file, word-erase and
literal-next characters `stty` set, and lets Ctrl-S, Ctrl-Q, Ctrl-V and
Ctrl-O through. It takes the terminal before drawing the prompt and gives
it back before running a command. Pasted lines run in order. The editor
starts the prompt at column zero without asking the terminal for its cursor
position. Late replies to queries issued by other programs are not filtered.
Tab completes a command name (built-ins, reserved words,
functions, programs on `PATH`), a file name (relative, absolute or under
`~`, quoted so the shell reads it back as itself) or a variable's name
after `$` or `${`. A path such as `$HOME/` or `${PROJECT}/` uses the
variable's current value for lookup, including relative paths and paths
with spaces, without replacing the variable text you typed. Double quotes
allow this lookup; single-quoted and escaped dollars stay literal. Unset or
empty variables offer no paths. Newly inserted filename bytes are quoted,
but the prefix is not rewritten: double-quote a variable containing spaces
to avoid field splitting when the completed word runs. Here-document
delimiters and bodies are not completed. An unquoted `~/` uses `HOME`;
quoted or escaped tilde prefixes name literal directories. `~user` lookup
is not supported.
A second Tab lists the candidates in columns sized to
the window. History: `fc`, a shared `HISTFILE` kept to `HISTSIZE`
(1000 entries when it is unset), Ctrl-R, vi's `v`, and `!` in `PS1`.
History defaults to `$HOME/.sh_history` when `HISTFILE` is unset. Each entered command is appended before it runs,
including `exec`, `reboot` and `poweroff`. Nothing at the prompt waits for
the disk; the file and its directory are synced once, when the shell ends
(by `exit`, the end of input or a hangup). A clean reboot, poweroff or
logout loses nothing; a power cut or crash can lose the last few seconds
the kernel had not written back, and the zeros such a crash can leave in
the file are passed over. Persistence still needs a writable home on
a persistent filesystem: a live system's memory-only home cannot survive a
reboot, and a history file pelt cannot use is named once on standard
error. An idle prompt costs nothing: it
waits for a key or a signal without waking.

**Friendly, on by default.** At an interactive terminal prompt (standard
input and standard error terminals) pelt starts with `friendly` on, and with
it the keys, suggestions, filtered history, colours, words and prompt below;
`set +o friendly` turns it all off. Invoked as `sh` (`sh`, `-sh`,
`/bin/sh`: argv[0]'s basename, as PAX starts it) friendly is off by default
and on when asked (`set -o friendly -o suggest -o histsearch`); with
`--posix` it stays off even when asked for, and a script, `-c` or a pipe
never uses it. Each feature has its own `set +o` too.

**Friendly keys.** `friendly` adds Alt-. (Alt-_ too) to
insert a previous history word, cycling backward on repeats; a ten-entry
kill ring and yank-pop; transpose, case, grouped undo, history-end, numeric
argument and mark keys. `bindings` prints the live key table for emacs or
vi mode; `bindings -l` lists actions, and neither changes a binding. The
complete bytes, stty precedence, reference comparisons and named omissions
are in [`docs/KEYS.md`](docs/KEYS.md). The quit character clears pending
input without sending a signal or changing status.

For these keys alone, `set +o friendly_keys`.

**Suggestions and filtered history.** `suggest` and `histsearch` are on
with friendly's default: bright-black history, file and command suggestions
plus prefix-filtered Up/Down and a Ctrl-R history pager. Suggestions are drawn, not typed: Enter runs only the input
you entered. Right/End/Ctrl-E/Ctrl-F accept a suffix; Alt-F accepts a word,
Ctrl-Right a token. Enter in the pager copies a selection into the editor
without running it. `set +o suggest` and `set +o histsearch` turn each off.
See [`docs/FRIENDLY.md`](docs/FRIENDLY.md) for controls.

**Syntax colours.** `highlight` (on with `friendly`; `set -o highlight`
works alone) colours the edit line. Commands use the default foreground until
unresolved, when they are bright red. Quotes, variables, arguments,
redirections and comments have separate styles. `PELT_COLORS` customizes
them with 16-colour, indexed or RGB values. Colour never enters the input,
history, undo or kill ring. `set +o highlight` removes syntax and suggestion
colours. All three standard descriptors must be terminals; scripts, `-c`,
pipes, `--posix` and `TERM=dumb` are unchanged. Details and fish-variable
equivalents are in [`docs/FRIENDLY.md`](docs/FRIENDLY.md).

**Words at the prompt.** `friendly` also enables `abbr`,
`complete` and `histexpand`. `abbr gs git status` saves an abbreviation
under `$HOME/.pelt/abbr`; `abbr list` shows the saved expansions. A whole
unquoted command word expands on Space or Enter. Tab offers descriptions
in a bounded pager; selecting a row
never executes, and Enter accepts it without running the line. An explicit
option-completion Tab may run a literal command's `--help` under a 50 ms
collection budget, cached per prompt. At Enter, `!!` recalls the previous
command and `!$` its last spelled shell word; the expanded line is echoed
and stored in history. All three options are separately switchable and
never change scripts, `-c` or piped input. Quoting, limits and controls are
in [`docs/FRIENDLY.md`](docs/FRIENDLY.md).

**Friendly prompt.** `friendly` enables `prompt_friendly`: a
fish-shaped user/host/path/status prompt, unless `PS1` was explicitly set.
Without that decoration, an unset-at-start `PS1` defaults to `# ` for
root (effective uid 0) or `$ ` otherwise.
The user comes from the effective uid's account, falling back to `USER`
and `LOGNAME` if no account is found. The host comes from `HOSTNAME` or
from the system.
A `prompt_right` function supplies display-only text, bounded to a third
of the terminal width and hidden below 40 columns or when input overlaps.
When den is available, the prompt paints first and runs one private
`den status --porcelain` probe for the live edit. A timely answer refreshes
that edit without touching the input or rerunning `prompt_right`. Enter
cancels the probe without delaying the command. A probe still running at
the next prompt is killed and not retried in that directory. No probe
runs per key, and an idle prompt never polls. Scripts, POSIX mode and an
explicit `PS1` do not use these prompt features. See
[`docs/FRIENDLY.md`](docs/FRIENDLY.md) for limits and custom-function costs.

**Job control.** `set -m` (on by default at an interactive prompt, also
in a script): each pipeline of programs runs in its own process group
and is handed the terminal, Ctrl-Z stops it, `jobs` (`-l`, `-p`), `fg`
and `bg` take every job id (`%n`, `%+`, `%-`, `%string`, `%?string`), a
job's ending or stopping is told before the next prompt (at once with
`set -b`), `wait` is cut short by a trapped signal, and `exit` or Ctrl-D
with stopped jobs warns once; the next one ends them (SIGTERM, then
SIGCONT) and leaves. A pipeline with a stage pelt runs itself, and
a foreground `( … )`, are jobs like any other: Ctrl-Z stops the whole of
it and `fg` continues it. A hangup is passed on as bash passes it: an
interactive shell that receives SIGHUP sends it to every job (SIGCONT
after it to a stopped one) and then dies of it, so a dropped ssh session
does not leave its jobs running; `disown` takes a job out of that, and
`nohup` still works. pelt keeps three explicit rules where bash differs:
an inherited ignored SIGHUP stays ignored (bash overrides it); a trapped
SIGHUP at the prompt runs its action and continues (bash leaves afterward);
and a refused `exit` with stopped jobs sets `$?` to 0 (bash sets 1).
`kill %1` (SIGTERM or SIGHUP) continues a stopped job so
it receives the signal (`tools/hangup-witness`, bash's table).

**Two hooks for a modern prompt.** An interactive pelt calls a function
named `command_not_found_handle` (bash's name) when a command's name is
found nowhere, in the shell's own environment and with the command's
words, so a `cd` there moves the shell: this is what `lope init pelt`
uses for no-prefix directory jumping. With `set -o autocd` (off by
default; `pelt -o autocd` too) a command that names a directory, with a
slash (`src/sh`, `/usr/share/`) or found nowhere (`..`, `child`), runs
as `cd -- NAME`, the way bash's `shopt -s autocd` and zsh's `AUTO_CD`
do; a function, built-in or program of that name still wins, and a
script ignores the option, as do a subshell, a command substitution and
a pipeline stage (bash's line). Where pelt parts from bash on the details,
`docs/CHANGELOG.md` says so.

**Refused execution.** A path found but not executable answers 126. At a
prompt it says `pelt: PATH: permission denied`; friendly mode adds one quoted
`chmod +x FILE` or `sh FILE` hint for a regular file, never a directory.
Scripts and friendly-off or POSIX prompts get no hint.

**Startup.** pelt is POSIX here too: an interactive shell runs the file
named by `ENV` before its first prompt (there is no `~/.peltrc`), so

```sh
export ENV="$HOME/.peltrc"          # in the shell that starts pelt
echo 'set -o autocd' >> ~/.peltrc   # and, with lope: eval "$(lope init pelt)"
```

## What it does not do yet

Each gap is named with the primitive it waits on in
[`tests/diff/PENDING.md`](tests/diff/PENDING.md) and
[`tests/session/PENDING.md`](tests/session/PENDING.md), and every
pending case still runs on every pass and is reported, never skipped.

`pelt --bash-subset=bash-core-1` selects an experimental, incomplete
language mode for script files, `-c`, streamed input and the prompt. It
covers the features in the [recorded surface](tests/bash/surfaces/bash-core-1.md),
not every Bash feature. The mode is off by default, independent of
friendly mode, and cannot be selected when invoked as `sh` or with `--posix`. A forked shell
inherits the selection; a new pelt invocation needs its own flag. There
is no command to change the selection after startup. See the
[differences ledger](docs/BASH-DIFFERENCES.md). This mode does not make
pelt a replacement for bash.

- Where wolf's `os_fork` does not fork (the checked machine of `wolf
  test` and `wolf conform-run --checked`, which answers `unsupported`),
  a subshell, a list after `&` and a pipeline stage pelt runs itself
  still run inside the shell: they are no jobs there, and a stage runs
  to its end before the next starts.
- `trap` and `kill` know the signals POSIX names and no other (not
  Linux's `IO`, `PWR` or the real-time ones).
- A SIGHUP that comes while the `read` built-in, or a command
  substitution, waits on its input is answered when that read ends: no
  read is torn by a signal in wolf, and those reads do not wait on one.
- A byte that is not UTF-8 cannot reach a program: a `$'…'` that would
  make one is refused, and a command substitution's becomes `?`.
- Waits for a job still use pelt's own `poll(2)` bridge and look again
  once a second (`tools/wait-replay`). It was added for wolf 0.2.36's
  signal drain thread, which could end during concurrent forks and child
  exits (pelt#98, pelt#114). The pinned runtime includes the later drain
  fix; the bridge remains until its removal is measured (pelt#117).
- `test -r`, `-w` and `-x` read the mode bits for the shell's own ids
  rather than asking `access(2)`, so a read-only or `noexec` mount and
  ACLs are not seen.

## How it is tested

Nothing here is believed without a recording. Every tool below is in
the tree so the measurement can be taken again.

| tool | what it checks |
|---|---|
| `tools/difftest --bin target/release` | the differential corpus, every case's output, status and files against the expectation recorded from dash |
| `tools/session --bin target/release` | typed sessions through a pseudo-terminal, byte for byte against `dash -i` |
| `tools/oracle-record`, `tools/session-record` | record a new case's expectation from the oracle (in its image: `tools/oracle-container`) |
| `python3 tools/oracle-test` | the recorders refuse any dash or bash but the exact ones `tests/diff/ORACLE` names, by package and program digest |
| `tools/exec-witness`, `tools/signal-witness`, `tools/hist-witness`, `tools/edit-witness` | one behaviour each, measured on the live process (the same pid after `exec`, a signal's disposition, the history file, the editor) |
| `tools/shadow-witness`, `tools/colour-witness`, `tools/words-witness`, `tools/prompt-witness` | display-only suggestions, syntax colours, abbreviations, history events, described completion, prompt precedence and VCS deadlines, raw resets, resize, idle memory and per-key latency |
| `tools/reap-witness` | a test case that times out leaves nothing running |
| `tools/wait-replay` | pax's F0 replay of fork shapes typed into pelt many times, the stalled `wait` of pelt#98 counted |
| `tools/script-census` | the 80 real scripts, run as under dash |
| `tools/clause-census` | the POSIX statement table, counted |
| `tools/syscall-census`, `tools/loop-rss`, `tools/shape-rss`, `tools/session-rss`, `tools/glob-rss` | what a command costs in calls and memory |
| `tools/shape-rss-test` | one-process sampler contracts, malformed readings, live checkpoints and a planted hang that retains its failure trace; `PELT_TEST_SHELL` selects the pelt binary |
| `tools/shape-rss-rig-test` | bounded proof-chunk accounting and stop-at-first-red controls |
| `tools/session-selftest`, `tools/session-readiness-test` | positive editor/canonical-prompt readiness after blocking operations, explicit canonical-mode exceptions, steps that wait past the prompt's cursor query, idle samples only after an editor acknowledgement, and the controller's negative controls |
| `tools/history-paths-witness`, `tools/sync-delay.c` | history saved while a command runs and before `exec`, a command launched and a prompt returned with no sync in their way (every sync slowed by a test-only interposer), the sync at exit and at a hangup, and variable-path lookup |
| `tools/check-fmt`, `tools/check-test`, `wolf test` | the formatter's fixed point, the unit tests |
| `python3 tools/bench/check-array-call.py --results DIR` | compare total child CPU for bare and guarded array arguments to a function against a baseline on one quiet CPU; `--script array` and `--script guard` print the workloads, and `check-array-call-test.py` checks the scorer |
| `python3 tools/bench/check-loop.py --results DIR`, `python3 tools/bench/check-loop-test.py` | recorded 1,000- and 100,000-turn loop results using total child CPU and paired improvement; reports by default, with ratio gating only under `--pool-gate` outside hosted CI |
| `python3 tools/status-witness --selfcheck target/release/selfcheck --pelt target/release/pelt` | readonly status-builtin route counters and paired eligible/general differential probes; `--probe-candidate` runs the same executor through the test driver and reports fallback counters |
| `python3 tools/status-probe --source "$PWD" --output ../pelt-status-probe --tier release --wolf "$PWD/.wolf-bin/wolf" --std "$PWD/.wolf-bin/std"` | builds only an isolated, instrumented test executor; prints its complete two-file generated diff and records source, diff and binary identities without editing or rebuilding the ordinary interpreter inputs |
| `python3 tools/status-census --selfcheck ../pelt-status-probe/probe --probe-manifest ../pelt-status-probe/probe.json --pelt target/release/pelt --output counts.json` | report-only parent-interpreter coverage, separate missing-counter and behavior-mismatch classes, and raw ordinary/probe outcomes; existing parse/stdin and reexecuted-shell exclusions remain explicit, with no child aggregation |
| `python3 -I tools/contract-test` | the bash-core-1 manifest names every feature of its surface once, as planned, matching the surface list, and the surface document states its language boundary |
| `python3 -I -B tools/bash-mode-test --pelt target/native/pelt --selfcheck target/native/selfcheck` | startup selection and refusal, inherited mode in shell contexts, and friendly defaults at a real terminal |
| `tools/bash-oracle-ci` | build and verify the pinned default-bash oracle, check the harness smoke recordings, and test separate census and difference accounting; no bash features of pelt are certified |
| `python3 tools/status-census-test` | moved-anchor rejection, generated-diff/source tampering, independent missing/mismatch reasons, raw outcomes and legacy runner compatibility |

The controlled pool record gates the short ratio at 3.46, the long ratio at
3.00, and at least 5% paired CPU improvement over the interleaved baseline.
Reference A/A and timer-floor checks remain required. Hosted CI reports these
ratios without gating, even if `--pool-gate` was supplied. Malformed records or
failed measured children still fail the record-integrity check.

The durable census writes a cumulative prefix after each counted entry or
readonly-route selection. A valid case reports `1 + total + done` data-write
requests plus one owner-record write; temporary handles close before script
commands run. These are write API requests, not a claim about physical disk
writes. The generated probe's extra work can change signal-bounded loop counts,
so event weights and exclusions stay visible and the percentage is not offered
as representative workload coverage. Optional Linux pool wall measurements keep
`normal.wall_ns` and `probe.wall_ns` apart: probe time includes observation and
is never reported as ordinary pelt performance. The old `--smoke` final-marker
check remains available but does not claim durable observation. Failed records
and raw bytes are kept; output files are not overwritten.

`PELT_SHAPE_TRACE_DIR` selects where `tools/shape-rss` retains failure-only
IO rings and process snapshots taken before cleanup. EOF, exit and deadline
expiry are reported separately; the ten-second prompt deadline and memory
bounds are unchanged.

Unlabelled PRs run one cheap job. The `ci` or `full-matrix` label runs the
full CI set; trunk pushes run it only on cross-cutting paths, and leave out a
macOS leg that a run at the same commit, over the same tree, already ran
green (the plan names that run). The nightly
still re-runs every host/compiler leg and opens an issue when red, except at a
commit whose `tier all` is already green from the last 144 hours: that night
runs nothing, its last job is named `tier skipped`, and the run's page names
the green run that covers it. A skipped night is green but tested nothing, so
the last night that tested trunk is the last `tier all` check, not the last
green scheduled run; a commit that does not move is still tested in full at
least every seventh night. The typed sessions are a job
of their own beside the gauntlet's, on each host and compiler tier. Each change's prediction,
measurements and what it left undone go with its pull request; the records
once kept under `notes/` are in the history at c34932e.

## Layout

```
src/pelt.lu        the program (over the module src/sh/)
src/sh/            parse, expand, exec, redir, builtin, jobs, signal, kill,
                   edit, edit_prompt, edit_abbr, edit_events, edit_completion, edit_help,
                   complete, hist, interact, arith, pattern, umask, …
tests/diff/        the differential corpus (.sh cases, .meta expectations)
tests/session/     the typed sessions (.tr transcripts, .meta)
tests/reap/        the reaper's cases
tests/census/      the 80 real scripts
tools/             the build and every measurement tool above
docs/              CENSUS.md, PLAN.md, CHANGELOG.md
notes/             the one proof rig a test loads (other records: history at c34932e)
ci/                the tier planner and its tests
wolf-toolchain.toml  the pinned compiler and interpreter, by digest
```

## Contributing

[`CONTRIBUTING.md`](CONTRIBUTING.md) is the full guide. In brief:

- dash is the oracle and bash the second opinion, both as black boxes.
  Never read any shell's source; pelt's licence depends on it.
- A behaviour change comes with its case, recorded from the oracle and
  seen red before green.
- Build with the pinned toolchain only; the pin moves in its own commit.
- `docs/CHANGELOG.md` gets an entry.

## Licence

GPL-3.0-or-later (`LICENSE`), with the wolf Training Data Permission
(`LICENSE-TRAINING-DATA`), as boreutils.
