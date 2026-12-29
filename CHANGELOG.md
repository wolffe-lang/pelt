# Changelog

## Unreleased

- **Selected Bash mode:** Time a pipeline with `time` or `time -p`, in the form `TIMEFORMAT` sets.
- `times` prints the processor time of the shell and of the children it has waited for, where it always printed zeros.
- Starting a program changes only the environment entries that differ since the last start, where every exported variable used to be set again each time.
- A program run in the background without job control starts without copying the shell's memory on Linux, when the command has no redirection of its own and the shell has nothing open above descriptor 2.
- A shell started with standard input, output or error closed (`sh script >&-`) now starts programs, each with that descriptor closed, as under dash. A file the script opens is no longer taken for the closed one: `echo` with standard output closed is a write error instead of writing into that file, and `read` with standard input closed finds no input.
- Release archives carry `THIRD-PARTY-NOTICES`: the licences of the code every program built with wolf contains. It also has Unicode's, for the character widths.
- **Selected Bash mode:** Call a builtin directly with `builtin`, even when a same-name function is defined.
- **Selected Bash mode:** Classify commands with `type -t` and query executable paths with `type -p` or `type -P`.
- **Selected Bash mode:** Assign formatted output without printing it using `printf -v`, including to indexed array members.
## 0.2.0

Pelt 0.2.0 adds an experimental Bash subset, enabled with `pelt --bash-subset=bash-core-1`. It supports sparse indexed arrays, basic `[[ ]]` tests and C-locale regular-expression captures, scalar arithmetic commands and C-style loops, process substitution and here strings, `printf %q`, comma-list brace expansion, scalar indirection and pattern replacement, basic `mapfile` and `readarray`, and the `BASH_SOURCE` stack. It also supports core-file limits with `ulimit -c`, and the statuses of a foreground pipeline's stages in `PIPESTATUS`. The subset is off by default and is not a replacement for Bash. Associative arrays, general extended globs, Bash prompt hooks, and resource limits other than the core-file limit remain outside this subset.

Timed `read -t` is not in this release. On macOS, the wolf runtime's wait does not report a FIFO whose writer has gone with nothing left to read ([wolf-lang#1484](https://github.com/wolffe-lang/wolf-lang/issues/1484)). A timed read from such a FIFO would wait out its whole timeout instead of seeing the end of the input. Timed read will come in a later release, once the runtime reports that end and every recorded case passes on both Linux and macOS.

The Bash feature census checked 97 rows: 29 supported in the recorded scope, 10 partial, and 58 missing. This is a count of feature rows, not a script-pass rate. Default invocation keeps the existing POSIX behavior; invocation as `sh` and `--posix` do not enable the Bash subset.

## 0.1.0 — 2026-12-12

- First 0.1.0 release of the POSIX shell, with the documented compatibility boundaries and named pending cases preserved. See docs/CENSUS.md and docs/CHANGELOG.md for the behavior ledger and development history.
- Add `pelt --version` and align it with the package manifest.
- Require the complete all-tier gate, including both macOS compiler tiers, before staging checksummed archives as a draft.
- History is appended before each interactive command runs and synced once, when the shell ends by `exit`, end of input or a hangup. Nothing on the interactive path waits for the disk. With `HISTSIZE` unset the history keeps 1000 entries.
- Variables such as `$HOME/` and `${HOME}/` name completion paths; the typed text stays intact and nothing is executed.
- Editor test controllers wait for the editor's readiness, and idle samples start only after the editor has answered a key.
- Linux runners are pinned to ubuntu-24.04, and the release gate is regenerated from that CI.
- A readonly variable assigned as a prefix to a program is refused, as dash and bash --posix refuse it (#168): the program does not run, the message is `r: is read-only` and the status is 2. A script that relied on the program running now stops at that line. For a function or a regular built-in, the message now goes where the command's own `2>` sends it.
- Prefix assignments made before a refused readonly one are put back at the prompt, and are made for a program too, so an EXIT trap sees them as in dash (#172).
- A special built-in's redirections are performed before its prefix assignments, as in dash and bash --posix: `x=old; x=new : > "$x"` makes `old`. Where the two shells differ, pelt gives dash's answer.
- In arithmetic, an assignment as the third operand of `?:` (`0 ? 4 : y=3`) is refused, as in dash and bash --posix (#178).
- A command's redirections are opened once (#156): a FIFO target no longer sees two opens, and under `set -C` a command that is not found reports status 127.
- A here-document too large for a pipe goes through a temporary file in /tmp when TMPDIR's directory cannot hold one (#165).
- `fc` lists and re-executes the inherited history in a subshell, a pipeline stage or a command substitution of an interactive shell (`fc -l | tail`, `$(fc -ln -1)`).
- A history file damaged the way a crash damages it (runs of NUL bytes) is read past instead of disabling history; a history file that cannot be used is named once on standard error, and a failed append is reported once and retried.
- Completion leaves here-document delimiter words alone, and a quoted or escaped tilde completes a literal directory.
- Arithmetic reads each token once, and a value that is a single arithmetic expansion is taken from the evaluator directly. Nothing pelt prints or does changes.
- In arithmetic, a bare `LINENO` reads the current line, as `$LINENO` does (#177): `$((LINENO))` no longer reads 0.
- Built with wolf 0.2.44 and lupin 0.1.63, pinned by digest in `wolf-toolchain.toml`.
- The oracle of record is Arch's dash 0.5.13.4-1, with bash 5.3.20-1 as the second opinion, recorded in an image whose inputs are pinned by digest.
- Known limits: at an 8 MiB stack, a shell function recursing past about 1,200 levels ends pelt on the release tier, where dash and bash --posix go past 5,000 (#184). At the prompt, lines typed or pasted ahead, before pelt shows its prompt or while a command runs, are lost after the first (#153). `times` prints zeros instead of the shell's and its children's times (#131). docs/CENSUS.md lists every POSIX clause still missing.
