# Changelog

pelt has no releases yet; the entries below are trunk's, newest first.
Before this file, what each change did is in `notes/` (one record a
change, in the history at c34932e) and in the README's status.

## Unreleased

- Shell functions and sourced files recurse as deeply as they did before `export -f` was added, which had made each level use more stack. On Linux x86-64 with an 8 MiB stack, a release build completes 1,309 levels of a recursive function and 1,121 of a file that sources itself, and a native build completes 224 levels of the function. CI now requires those depths.

- The friendly prompt paints without waiting for den. A timely result refreshes the current edit, and Enter starts the command without waiting for the probe (#369).
- Pasted and typed-ahead lines keep their order instead of vanishing after the first (#153).
- The editor takes the terminal before the prompt appears, so the first key is drawn once (#370). It starts the prompt at column zero by writing output, not by asking the terminal, so a delayed reply to pelt can no longer be mistaken for input (#368).

- **Selected Bash mode:** Time a pipeline with `time` or `time -p`, in the form `TIMEFORMAT` sets.

- `times` prints the processor time of the shell and of the children it has waited for, where it always printed zeros.

- Pin wolf 0.2.49 and lupin 0.1.64. The new runtime fixes a macOS hang
  opening a FIFO when a signal arrives as the other end connects. This
  affects the process-substitution output-redirection case (#356). The
  standard-library revision and the recorded shell behavior are unchanged.

- Starting a program changes only the environment entries that differ since the last start, where every exported variable used to be set again each time.
- A program run in the background without job control starts without copying the shell's memory on Linux, when the command has no redirection of its own and the shell has nothing open above descriptor 2.

- A shell started with standard input, output or error closed (`sh script >&-`) now starts programs, each with that descriptor closed, as under dash. A file the script opens is no longer taken for the closed one: `echo` with standard output closed is a write error instead of writing into that file, and `read` with standard input closed finds no input.

- **Selected Bash mode:** Export a named function to Bash children with `export -f` and remove that mark with `export -nf`. Pelt never imports functions from the environment.

- Reading a script file no longer keeps a second copy of its bytes alongside the decoded text.

- **Selected Bash mode:** Call a builtin directly with `builtin`, even when a same-name function is defined.
- **Selected Bash mode:** Classify commands with `type -t` and query executable paths with `type -p` or `type -P`.
- **Selected Bash mode:** Assign formatted output without printing it using `printf -v`, including to indexed array members.
- **Selected Bash mode:** `PIPESTATUS` reports the raw statuses of the most recent foreground pipeline in stage order, before `pipefail` or `!` changes the overall status. A simple command leaves one entry.
- **Selected Bash mode:** An indexed element assignment expands its value before evaluating its subscript, so changes the subscript makes are not visible to that expansion.
- **Selected Bash mode:** Read and set core-file limits with `ulimit -c`. Limits are inherited by children. Other resources and default shell modes are unchanged.
- **Selected Bash mode:** A comparison such as `[ "${#a[@]}" = 0 ]` no longer retains a copy of its arguments each time it runs.
- **Selected Bash mode:** List declarations such as `local a=(one two)` reuse literal words. When expansion only reads shell state, pelt discards the temporary fields after each list. Lists that assign variables during expansion or run command substitutions still use the original path.
- **Selected Bash mode:** Search C-locale extended regular expressions with `[[ value =~ pattern ]]` and read captures from `BASH_REMATCH`.

- **Selected Bash mode:** An empty subscript, a negative slice length, or the count of an unset name under `set -u` ends the rest of the complete command being read, not only the simple command, and sets `$?` to 1. With `set -e` on, the shell exits.
- **Selected Bash mode:** Under `set -u`, the length of a member of a name with no binding is an error, as reading the member is.
- **Selected Bash mode:** A command that reads an array no longer keeps its expansion for the shell's life: its words are expanded in a scratch region with a copy of only the members they read.
- **Selected Bash mode:** Infer indexed arrays from local and declare compound operands.
- **Selected Bash mode:** Expand guarded indexed lists without losing field boundaries.
- **Selected Bash mode:** Read redirected lines with mapfile and readarray.
- **Selected Bash mode:** Read split fields into indexed arrays.
- **Selected Bash mode:** Keep exported indexed arrays out of child environments.
- **Selected Bash mode:** Protect every member of a readonly indexed binding.
- **Selected Bash mode:** Print reusable indexed declarations with sorted keys.
- **Selected Bash mode:** Scope indexed declarations to the current function.
- **Selected Bash mode:** Guard missing and empty indexed elements before nounset.
- **Selected Bash mode:** Remove indexed members without discarding their siblings.
- **Selected Bash mode:** Slice indexed arrays by key and populated member count.
- **Selected Bash mode:** The indexed tests now cover scalar updates,
  comma, power and bases in subscripts, plus explicit array expansions in `[[ ]]`.
- **Selected Bash mode:** List indexed keys and count members and bytes.
- **Selected Bash mode:** Preserve field boundaries when expanding indexed values.
- **Selected Bash mode:** Append to indexed lists and individual elements.
- **Selected Bash mode:** Parse and assign compound indexed lists.
- **Selected Bash mode:** Evaluate arithmetic and negative indexed subscripts.
- **Selected Bash mode:** Store sparse indexed elements and share zero with scalar reads.
- **Selected Bash mode adds scalar arithmetic and conditionals.** Arithmetic
  commands, C-style loops, scalar increments, power, comma and radix
  constants follow the recorded Bash rows. Basic `[[ ]]` keeps operands
  unsplit and supports quoted patterns and standalone alternatives on the
  right. Arrays and regular expressions remain separate.
- **Selected Bash mode adds scalar redirection and expansion forms.**
  `<<<` supplies an unsplit word with one appended newline. Scalar pattern
  replacement, scalar and positional indirection, `printf %q`, and nested
  comma-list brace expansion follow the recorded Bash rows. The default,
  `--posix`, and `sh` modes keep their existing behavior.
- **Selected Bash mode adds scalar conveniences.** `source`, scalar `+=`,
  `SECONDS`, `RANDOM`, scalar and positional substring expansion, and
  Bash-style `echo` options are available with `--bash-subset=bash-core-1`.
  `RANDOM` repeats after reseeding but does not use Bash's sequence. Default
  mode, `--posix`, and `sh` keep their existing behavior.
- **Selected Bash mode supports bare scalar `local`.** `local NAME`
  starts unset in a new function frame; repeating the declaration in the
  same frame keeps the local value. An outer read-only name stays read-only.
  Default mode, `--posix` and invocation as `sh` keep their dash behavior.
- **Unquoted POSIX scalar parameters** can be used directly as a single
  argument when their value is nonempty and neither field splitting nor
  pathname expansion can change it. The current `IFS` and `set -f` apply.
- **POSIX function calls** skip a redundant expansion attempt when the
  command is already a known function. Simple arguments use the caller's
  variables and positional parameters directly, before the call changes them.
- **Standalone assignments in POSIX mode** no longer copy the shell's
  variable table for literals, scalar variables, joins of both, a prefix
  or suffix removed by a plain pattern, or read-only arithmetic.
  Assignments that need other expansions, redirections or tracing still
  use the general path.
- **`abbr` accepts common fish-style commands.** Use `abbr gs git status`
  or `abbr --add gs git status`, `abbr --erase` to remove a name,
  `abbr --list` for names only, and `abbr --show` or bare `abbr` to print
  commands ready to paste back. The original forms and the saved file
  format are unchanged.
- **Bare `LINENO` in arithmetic reads the current line.** `$((LINENO))`
  now agrees with `$(($LINENO))` rather than reading an absent table
  entry as zero. Functions and assignments retain the same bash-like
  line policy as `$LINENO`; unset and multiline assignment-only line
  behavior are separate. Other arithmetic names keep ordinary lookup.
- **Completion respects literal delimiters and tilde prefixes.** Tab leaves
  here-document delimiter words alone rather than expanding variables in
  them. Quoted or escaped tilde prefixes complete literal directories,
  not paths under `HOME`. Existing variable-path lookup and unquoted `~/`
  completion keep the spelling already typed.

- **History reads past defined crash-shaped damage and reports failures.**
  NUL runs ending at a newline, a 512-byte boundary or the end of the
  file no longer disable history permanently: the lines they touch are
  dropped, other valid entries are read, and new commands keep appending.
  Other NUL shapes and invalid UTF-8 outside that damage remain refused
  without rewriting the file. A requested file that cannot be used is
  named once on standard error; an append failure is reported once and
  its entries are retained for retry. With no HOME or HISTFILE, no file
  was requested and nothing is said. Startup compaction now uses the
  running shell's twice-HISTSIZE threshold rather than replacing the
  file on every start above HISTSIZE. Append-before-run, end sync and
  the prompt path are unchanged. This is robustness for damaged files,
  not a claim that every real power cut preserves history.
- **`fc` works in a subshell, a pipeline stage or a command substitution
  of an interactive shell.** `fc -l | tail`, `(fc -ln -1)` and
  `$(fc -ln -1)` were refused with "the shell is not interactive".
  These contexts now list and re-execute the history inherited from the
  interactive shell. Re-executed commands are not entered there, so the
  parent shell's list and history file retain what was typed at its
  prompt. A self-re-executing chain still stops at the existing depth
  bound of 32. Noninteractive scripts still have no history. dash lists
  the same entries without the tab XCU gives `-n`'s format, here as at
  top level.
- **The toolchain is wolf 0.2.44 with lupin 0.1.63.** The standard
  library follows the compiler archive. Compared with the previous
  0.2.36 pin, release code generation keeps hot call cycles together,
  avoids reshuffling units after unrelated edits, and inlines small
  helpers with mutable parameters before partitioning. Literal-path
  spawn failures preserve ENOTDIR. This pin changes no shell source
  or recorded expectation; the separate wait bridge is retained.
- **An assignment as `?:`'s third operand is refused (pelt#178).** In
  arithmetic, `0 ? 4 : y=3` is `(0 ? 4 : y) = 3` by C's grammar, which
  POSIX arithmetic follows; dash and bash --posix refuse it whichever
  operand the condition picks. pelt assigned `y` when the condition was
  false and accepted the text when it was true. The middle operand
  (`1 ? y=3 : 4`) and an assignment in parentheses (`0 ? 4 : (y=3)`)
  are unchanged. The cost: on the release tier, arithmetic nested in
  parentheses reaches about 5% less deep (28,906 levels at an 8 MiB stack
  on Linux x86-64, from 30,625), because the frame of the function that
  reads `?:` is 16 bytes larger; `notes/evaluator-corners.md`, in the
  history at d804638, says why.
- **Rows for how deep a call can go, and for LINENO.** pelt's stack
  holds a shell function recursing about 1,200 levels on the release
  tier and about 140 on the native tier at an 8 MiB stack, where dash
  and bash --posix go past 5,000 (pelt#184). Floor rows hold what pelt
  reaches today; three deeper rows are pending. `LINENO` after `unset LINENO` (pelt#185) and in a command of
  assignments that spans lines (pelt#186) remain pending; bare arithmetic
  `LINENO` is corrected above. `notes/evaluator-corners.md`, in the
  history at d804638, has the measurements.
- **An assignment value that is one arithmetic expansion is taken from
  the evaluator as it stands.** In `i=$((i+1))`, bare or as
  `i="$((i+1))"`, the value is the expansion's result: no tilde
  expansion, field splitting or pathname expansion applies, and the
  result is an integer. pelt copied it through its word expander's two
  buffers and back; it now takes the evaluator's result directly, for
  plain assignments, prefix assignments before a command, and the
  arguments of `export`, `readonly` and `local`. Any other value takes
  the expander as before. Nothing pelt prints or does changes. Six new
  differential cases, recorded from the oracle image, guard the values
  that must keep the expander (text before or after the expansion, two
  expansions, quoting around part of it, a tilde), the three routes, and
  the trace under `set -x`.
- **Arithmetic text with nothing to expand goes straight to the
  evaluator.** An arithmetic expansion's text is expanded as if in double
  quotes, where only `$`, the backquote and the backslash do anything;
  pelt passed every text through its word expander first, byte by byte.
  A text with none of the three is now handed to the evaluator as it is.
  Nothing pelt prints or does changes. Four new differential cases,
  recorded from the oracle image, guard the bytes that must still be
  expanded and those that must not be: a tilde, a newline, nested
  parentheses, quotes, and the expander's own marks. The repository's
  measuring notes, with the layout controls and the rule that judges a
  count, are new in `docs/MEASURING.md`.
- **The prefix assignments before a refused readonly one are undone at
  the prompt, and made for a program too (pelt#172).** In
  `a=1 b=1 r=2 cmd` with `r` readonly, the assignment to `r` is refused,
  but `a` and `b` come before it. Typed at the prompt after a function
  or a regular built-in, pelt used to leave `a=1 b=1` behind; it now
  puts back the values they had, as after a command that runs, and as
  dash and bash --posix do. For a program, pelt used to refuse before
  making any of them, so an EXIT trap in a subshell or command
  substitution that the refusal ended saw the old values; it now makes
  them in order first, as for a function, and that trap sees `a=1 b=1`
  as in both reference shells. One visible change where the two shells
  differ: at a script's top level, the refusal after a program now ends
  the shell with `a` and `b` made, so an EXIT trap there sees them, as
  in dash (bash --posix goes on instead, with them undone); after a
  function or built-in it already did. Four new differential cases and a
  session case, recorded from the oracle image, cover the subshell and
  command-substitution traps for every kind of command, both top-level
  cases, and the prompt.
- **A readonly variable assigned as a prefix to a program is refused
  (pelt#168).** `r=2 cmd` with `r` readonly used to run `cmd` with the
  prefix's value in its environment, where POSIX makes the assignment a
  variable assignment error and dash and bash --posix refuse it. pelt
  now refuses it for a program as it already did for every other kind
  of command: the command does not run, the diagnostic is
  `r: is read-only`, and the status is 2. This is a visible change: a
  script that relied on the program running now stops at that line
  with status 2, as in dash; an interactive shell says so and returns to
  the prompt. For a function or a regular built-in, the same diagnostic
  now goes where the command's own `2>` sends it, as dash's does, rather
  than to the shell's standard error. Four new differential cases and a
  session case, recorded from the oracle image, cover a program in every
  form and context, the status, the redirections and the interactive
  prompt.
- **A special built-in's redirections come before its prefix
  assignments, as in dash and bash --posix.** pelt made a special
  built-in's prefix assignments first, so its redirection words and
  here-document bodies saw them: `x=old; x=new : > "$x"` made `new` where
  both reference shells make `old`. POSIX lets the two steps be taken in
  either order for a special built-in; pelt now takes the reference
  shells' order. The values are still expanded first, in order, each
  seeing the ones before it. On the fast path, a program with two or more
  prefix assignments no longer keeps the earlier ones in place through
  its redirections (`x=new y=1 cat > "$x"` now makes `old`, as one
  prefix always did). Three behaviours change where dash and bash
  --posix disagree; pelt now gives dash's answer in each, and a row pins
  each one: an assignment-only command with two prefixes makes `old`
  for `x=new y=1 > "$x"`; a readonly name as a prefix to a special
  built-in with a failing redirection reports the redirection after
  performing the ones before it; and the message about that readonly
  name goes where the command's own `2>` sends it. Seven new differential cases, recorded
  from the oracle image, cover every special built-in and the three
  pinned behaviours.
- **A temporary file goes to /tmp when TMPDIR's directory cannot hold one
  (pelt#165).** A here-document larger than a pipe is sure to hold reaches
  its command through a temporary file, made in TMPDIR's directory. When
  that directory existed but could not hold a file, pelt said so and the
  command read nothing; for a special built-in the shell ended. The file
  is now made in /tmp instead, and the command fails only when neither
  directory can hold it. Three new differential cases, recorded from the
  oracle image, cover every kind of command under a TMPDIR set for the
  shell and as a prefix.
- **Arithmetic reads each token once.** Every operand of an arithmetic
  expansion used to descend through ten precedence levels and try each
  level's operators by slicing the text and comparing strings, so `i+1` made
  44 operator probes and each further `+1` nine more. A token is now read
  once, taking the longest operator, and named by an integer kind; one table
  gives each binary operator its level. The grammar, evaluation order,
  short-circuit rules, results and error messages are unchanged. Six new
  differential cases, recorded from the oracle image, pin operator lexing
  near its near misses, assignment chains, side effects on the unevaluated
  side of `&&`, `||` and `?:`, every adjacent pair of precedence levels,
  long chains and tabs and newlines between tokens.
- **A command's redirections are performed once (pelt#156).** The fast path
  for a simple command opens its redirections and can still give the
  command to the ordinary path afterwards: when it is not found, when a
  file without `#!` must run as a script, or when a built-in reports an
  error. The ordinary path then opened every target a second time. A FIFO
  saw two opens (its reader an early end of file, then a second open that
  waited forever), and under `set -C` the file the first open created was
  refused as one that exists (status 2 instead of 127). The fast path now
  opens only a target whose second opening cannot be told from one: a
  regular file, a file not yet there (except `>` under `set -C`), and
  `/dev/null`. Any other target sends the command the ordinary way before
  anything is opened. Ten differential cases cover the shapes and their
  controls.
- **The oracle of record lives in a pinned image (pelt#69).** The CachyOS
  dash 0.5.13.4-1.1 that `tests/diff/ORACLE` named exists on no host now,
  and the pinned recording image could not be built: bash 5.3.20-2 never
  reached the Arch archive. The oracle is now Arch's dash 0.5.13.4-1, with
  bash 5.3.20-1 as the second opinion. Both are named in ORACLE by package
  and by the sha256 of the programs the corpus runs. Both are installed into
  an image whose inputs are pinned: the base by registry digest, every
  package file by sha256 (dash, libedit and bash). Before building, pacman
  must prove in the base that the files close over what it has installed,
  and the build prints what pacman would install. Nothing is published, and
  fish, which nothing reads, is no longer in the image. The recorders
  compared the host's dash package with ORACLE's text as a substring. That
  let a different build through, and with a pacman that answered nothing
  they recorded unchecked. They now refuse any dash or bash but the exact
  ones ORACLE names. `--check` names every drifting case with its old and
  new lines, and every second-opinion flag that would change; when the
  second opinion differs on a session, its transcript is printed.
  `tools/oracle-test` holds the refusals and runs in CI. Recorded from the
  image: the ten redirect-once cases, whose hand-written expectations dash
  matched exactly, gain their second-opinion flags; `test/c_files` now
  expects `-s` to hold for an empty directory, because the image runs each
  case in a tmpfs, and stays pending, since on btrfs an empty directory has
  no size; and fifteen session cases gain their first second-opinion flag.

- **Corpus diagnostics keep counter loss separate from shell behavior.** An
  isolated generated probe writes parent-counter prefixes to an externally
  owned case file, including before successful exec or fatal signal death.
  Its complete generated diff, file names, hunk counts and digest accompany
  the record; moved anchors and undeclared edits are refused. Ordinary and
  probe stdout, stderr and termination outcomes survive fixture cleanup.
  Counter absence, malformed data, mismatches and timeouts have distinct
  reasons. Observation remains report-only, with the existing exclusions,
  no child aggregation and probe wall time never labelled ordinary pelt
  performance. The ordinary interpreter sources and toolchain are unchanged.

- **Loop ratio bounds gate controlled pool records only.** The long bound
  is 3.00 times the reference CPU; short 3.46, paired improvement, reference
  A/A and timer-floor requirements are unchanged. The checker reports by
  default and hosted CI never gates ratios; `--pool-gate` enables the
  controlled record's decisions outside hosted CI. Record-integrity errors
  remain failures in either mode.

- **Readonly status builtins can avoid full shell setup.** Literal `:`,
  `true`, `false` and scalar `test` comparisons use a scratch-local route
  for literal words and whole quoted ordinary scalar parameters. Function
  overrides, tracing, redirections, prefix assignments, complex expansions
  and numeric errors keep the general path. Numeric comparison and error
  handling are unchanged. Differential probes expose accepted/fallback
  counters; a separate test driver measures parent-interpreter command
  coverage without adding a shell CLI option.

- **Arithmetic operator selection builds no temporary lists.** The same
  precedence levels and longest-operator order are selected directly from
  fixed strings. Assignment lookahead, short-circuit evaluation, errors and
  wrapping arithmetic are unchanged. Counted-loop result checks use total
  child CPU and report a longer row separately so coarse user/system clock
  splits do not decide the result.

- **History keeps 1000 entries by default.** With `HISTSIZE` unset, the
  list keeps the newest 1000 commands, not 128 (POSIX's minimum), and the
  file grows to 2000 before it is cut back to the newest 1000. At 128 the
  file was cut to its newest 128 each time it reached 256, so a day's
  commands, or a few shells sharing one file, soon pushed older ones out.
  bash keeps 500 by default and Ubuntu's stock `.bashrc` sets 1000, with
  2000 for the file. An explicit `HISTSIZE` behaves as before.

- **Editor test controllers wait for readiness, not just quiet.** A durable
  history write can leave the terminal in canonical mode while a command
  runs. Editor-screen fixtures now wait for the owned terminal's raw editor;
  fixtures that deliberately disable editing name their canonical prompt.
  Oracle recording and ordinary child-read/signal sessions keep their
  existing protocols. The cursor-position query before a prompt also runs
  in raw mode, so a submitted line's step waits until that query has been
  answered, and idle measurements start only after the editor has answered
  a key. Quiet intervals and prompt timeouts are unchanged.

- **History is saved before a command runs.** Interactive commands are
  appended before execution, not only before the next prompt or at exit.
  `exec`, `reboot`, `poweroff` and a foreground command still running no
  longer leave their history entry pending in memory. Nothing on the
  interactive path waits for the disk: a command starts at once, Ctrl-Z
  reaches a job that has just started, and a prompt comes back at once on
  a busy disk. The file and its directory are synced once, when the shell
  ends by `exit`, the end of input or a hangup. A clean reboot, poweroff or
  logout loses nothing; a power cut or crash can lose what the kernel had
  not written back (PAX: the last 5 seconds; ext4 by default: data within
  about 30). Replacing the file (compaction, `fc` retraction) is atomic
  across a crash on a journalled file system that orders data first, not
  on ext2 without a journal. Editing `fc` invocations are
  retracted; commands appended by another shell in the meantime are
  retained. A writable persistent filesystem is still required.

- **Variables can name completion paths.** `$HOME/`, `${HOME}/` and other
  simple named parameters use their values for path lookup, including
  relative paths and spaces. The typed variable text stays intact.
  Single-quoted and escaped dollars remain literal; an unset or empty
  path parameter offers no candidates. Lookup never executes a
  substitution or interprets a parameter operator. Here-document bodies
  are left alone.

- **Slow prompt probes back off.** Two consecutive 50 ms deadline misses
  stop `den status --porcelain` probes in that directory until a different
  working directory is seen at a primary prompt. A timely completion resets
  the count; the last same-directory answer stays dimmed, or no segment is
  drawn. No timed retry, background child or idle refresh is added.

- **Refused execution names the path.** At a prompt, a non-executable file
  or directory reports `pelt: PATH: permission denied`, status 126. Friendly
  mode adds one safely quoted action for a regular file only; other modes
  add no hint. `tools/refusal-witness`, inside `tools/exec-witness`, holds the
  file and directory rows to dash's status and checks noexec when provided
  by the container.

- **A hangup reaches the jobs, as bash's does.** An interactive shell that
  receives SIGHUP (the terminal hung up, or the signal was sent) with no trap
  naming it now sends SIGHUP to every job, and SIGCONT after it to a stopped
  one so that it is delivered, ends its stopped jobs as an exit does, and then
  dies of SIGHUP itself. Before, pelt died as dash does and left its background
  jobs running; on a system whose kernel does not hang up the terminal's
  foreground group, a dropped ssh session left even its foreground job
  running. `tools/hangup-witness` holds pelt to bash's table, measured from
  outside (`tests/hangup/expected`). A shell started with SIGHUP ignored keeps
  it ignored, unlike bash, which dies of SIGHUP even then. A trapped SIGHUP
  at the prompt runs its action and the shell goes on; bash instead leaves
  after the action there (but continues when the action follows a foreground
  job). These are pelt's rules, held by `ignored`, `trap` and `trap-fg` in
  `tests/hangup/expected`.

- **`disown`.** `disown [-h] [-ar] [job ...]` takes a job out of the table (no
  longer listed, waited for, named or sent a hangup; its processes run on and
  are still reaped), or with `-h` keeps it from a hangup only.

- **`kill` continues a stopped job.** SIGTERM or SIGHUP sent to a stopped
  job, by job id or by its process group, is followed by SIGCONT, so `kill %1`
  ends a job stopped by Ctrl-Z, as bash's does; other signals and process ids
  are left as they were.

- **The end of a shell with stopped jobs.** Ctrl-D with a job stopped warns
  once, as `exit` does (pelt used to leave at once). The second `exit` or
  Ctrl-D, and a hangup, send each stopped job SIGTERM and SIGCONT, as bash's
  do. A refused `exit` answers status 0, as dash's, not bash's 1. This is
  pelt's rule (`exit-stopped`, `exit-stopped-bg` in the hangup witness and
  `c_jc_ctrl_z`, `c_jc_exit_stopped` in the typed session corpus).

- **`%a` is counted as missing.** The census counted printf/8 (`%e %f %g %a`)
  as met on a case without `%a`; `printf/c_hex_float` (dash and `bash --posix`
  agree on it) now holds it pending, 532 of 548 statements (pelt#97).

- **The prompt witness's den starts in time.** Its stand-in `den` is a
  POSIX sh script, not Python, whose start alone outran the first prompt's
  50 ms on macOS runners (two nightly runs, pelt#93).

- **The loop's memory gate measures kept memory on Linux.** `tools/loop-rss`
  ran the loop at 10,000 and 20,000 turns in two processes and compared
  their peak resident sets, file-backed pages included, which can differ by a
  megabyte between two runs of the same build; one such jump failed
  trunk's gate with nothing growing. On Linux it now runs the loop in one
  process and compares the shell's own anonymous and swapped memory after
  10,000 turns and after 10,000 more, as `tools/shape-rss` does, under the
  same bound; macOS keeps the two peaks (pelt#118).

- **Friendly when asked, as `sh`.** A shell invoked as `sh` still starts
  with friendly off, and now honours an explicit `set -o friendly` (with
  `suggest` and `histsearch` by their own names), typed at its prompt or set
  in its `ENV` file, so a `/bin/sh` console can opt in. `--posix` stays a
  hard off (pelt#113).

- **The prompt names the system's user and host.** Where `USER`, `LOGNAME`
  and `HOSTNAME` are unset, the friendly prompt takes the effective user id's
  `/etc/passwd` name and the kernel's node name (Linux's
  `/proc/sys/kernel/hostname`), then `/etc/hostname`, before the bounded
  `hostname` probe and `?`. A minimal console environment no longer draws
  `?@?` (pelt#115).

- **No `wait` hangs on a lost signal thread.** With wolf 0.2.36, eight
  `true &` and a `wait` at an interactive job-control prompt could leave the
  runtime's signal drain thread gone and the `wait` parked for ever (the
  runtime's bug, fixed in wolf 0.2.37). A job's wait now parks in its own
  `poll(2)` and looks again each second, so it answers either way
  (pelt#114).

- **Quiet probes keep their standard descriptors open.** Friendly prompt
  `den`/`hostname` probes, explicit `--help` completion and the identity
  fallback use read-only `/dev/null` for input and write-only `/dev/null`
  for errors. Their captured output and timing budgets are unchanged. A
  failed null-device open skips the probe, and temporary handles close on
  every spawn path. User-written `<&-` and `2>&-` still close descriptors
  (pelt#111).

- **One-process shape memory checks.** `tools/shape-rss` reads each shell
  twice, after N and 2N turns, rather than subtracting separate processes'
  peaks. On Linux the shell reads its own anonymous memory plus swap; on
  macOS it pauses while its resident set is read. Checkpoints add no
  per-turn commands. Typed background jobs' successful completion notices
  are validated explicitly; other stderr still fails. All bounds are
  unchanged. Failure traces retain bounded IO history and pre-cleanup
  process snapshots, distinguishing EOF, exit and deadline expiry without
  increasing the prompt deadline. Sampler contracts and bounded proof-chunk
  controls run in CI.

- **Friendly by default.** An interactive shell at a terminal prompt starts
  with `friendly` on, with `suggest` and `histsearch`; `set +o friendly`
  turns it all off and each feature has its own `set +o`. Invoked as `sh`
  (`sh`, `-sh`, `/bin/sh`, read from argv[0]'s bytes) or with `--posix`,
  friendly is off and cannot be turned on; scripts, `-c` and pipes are
  unchanged. Every session compared with dash runs pelt as `sh`.

- **The sessions' own CI job.** The typed-session corpus runs in a job of
  its own on each host and compiler tier, so neither it nor the gauntlet
  nears its limit (pelt#99: the macOS gauntlet was cancelled at 45 minutes
  on most nights since the friendly sessions doubled the corpus).

- **Script corners.** `set -n` stops later commands within the same list
  or compound command, before expansions, redirections or background jobs,
  while the remaining input is still checked for syntax errors. Option
  listings include `monitor` and `nolog`, and `set +o` restores both.
  A PATH search meeting only a directory reports `Permission denied`:
  status 127 for a command or `command`, 126 for `exec`, as recorded from
  dash 0.5.13.4. A later executable still wins over a directory candidate.

- **Floating printf.** `%e`, `%f`, `%g` and their uppercase forms support
  signs, alternate form, field width, zero/left padding and precision.
  Decimal and hexadecimal operands round to binary64; decimal output rounds
  the exact value once, half-even. General notation is chosen after rounding.
  Signed zero, infinity, NaN, numeric prefixes and range errors have recorded
  differential cases. The original `printf/c_floats` expectation now passes.

- **Oracle image preparation.** `tools/oracle-image` and
  `tools/oracle-container` stage a digest-pinned, network-isolated recording
  path. It deliberately refuses to build: the required bash 5.3.20-2 archive
  is unavailable. No replacement version or working-image claim is made;
  the ordinary PR workflow is unchanged. See `tools/oracle/README.txt`.

- **Friendly prompt.** `prompt_friendly`, enabled by the opt-in `friendly`
  umbrella, shows user/host, an abbreviated HOME-relative path, nonzero
  status and the root/user marker. Explicit PS1 remains unchanged. A
  `prompt_right` function supplies width-bounded, control-escaped display
  text; a direct den porcelain probe has a 50 ms collection deadline and
  same-directory stale cache. Neither does idle or per-key subprocess work.
  All prompt text stays out of input/history/undo/kills. 32 typed sessions
  and raw precedence/storage/deadline/cost gates cover the addition; the
  compiler pin, scripts and existing expectations are unchanged.

- **Words at the prompt.** Friendly editing now includes persistent
  `abbr add/erase/list`, command-position abbreviation expansion on Space
  and Enter, a bounded described-completion pager, and Enter-only `!!` / `!$`.
  Each has its own option (`abbr`, `complete`, `histexpand`). Pager selection
  never executes, and history events are echoed and stored as expanded text
  without changing editable/undo/kill state. Explicit option-completion Tab
  may probe a literal external command's `--help` within a 50 ms collection
  budget; results are cached per prompt, with no idle or highlighting work.
  Scripts, `-c`, pipes and POSIX mode are unchanged; opt-in remains.
  64 new typed sessions and the raw words witness cover these boundaries.

- **Syntax colours while typing.** `set -o highlight`, also enabled by
  `friendly`, colours commands, arguments, quotes, variables, redirections,
  comments and operators without modifying input, history, undo or kills.
  `PELT_COLORS` selects portable, indexed or RGB colours with atomic fallback
  on malformed entries. Syntax errors gain a coloured source span and caret.
  Full redraw, incremental editing and resize share one renderer, with
  resets before cursor motion, pager rows, suggestions and execution.
  Highlighting stays opt-in at this pin and off for scripts, pipes, `-c`,
  `--posix`, `TERM=dumb` or a non-terminal standard descriptor. 45 new typed
  sessions and a raw-colour/reset/idle witness extend the unchanged corpus.

- **Suggestions and filtered history.** Opt-in `suggest` draws an exact
  history suffix or sorted file/command completion without inserting it.
  Right/End/Ctrl-E/Ctrl-F accept all; Alt-F accepts a word and Ctrl-Right a
  token. `histsearch` gives Up/Down a prefix filter and Ctrl-R a pager whose
  Enter accepts without executing. Both require `friendly` and default off
  at this pin. Bright-black suggestions never wrap or enter undo/kill state
  until accepted. 63 new typed sessions and a raw-byte/idle/cost gate cover
  the feature; existing corpus and session expectations are unchanged.

- **The corners (#68).** `set -v` writes a script's input, and a file
  `.` reads, to standard error as it is read, every line of a compound
  command and a here-document's body included; a `-c` string and an
  `eval` string are not input, as in dash (pelt#6). A command that
  cannot run is said in dash's words with dash's status: `not found`
  (127) for a path that does not resolve, the host's words for a link
  loop or a name too long (127), `Permission denied` (126) for a
  directory or a file without the execute bit (pelt#61). A file with no
  `#!` line that the kernel refuses is run as `/bin/sh FILE ARG…`, as
  dash runs it, after `exec` too (pelt#63). `trap -p` lists
  conditions (POSIX.1-2024), and a bad option to `trap` is dash's
  `Illegal option`; a built-in's failed write is dash's `I/O error`,
  status 1 (pelt#28). A special built-in's error under `command` no
  longer ends the shell; `export --`, `readonly --` and `printf --` take
  `--`; `export -p` and `readonly -p` list every marked name in one
  sorted list, an unset one too; `exit` in an `EXIT` trap keeps the
  status the shell was leaving with; `PWD` comes from the environment
  when it names the directory (pelt#16). `PS4` is expanded (parameters,
  arithmetic, command substitution) and an unset `PS4` is no prefix;
  `set -x` traces an assignment-only command; `$-` writes `b` where
  dash does and `I` for `ignoreeof`, and `set +o` lists `ignoreeof` and
  `notify`; `set -o ignoreeof` keeps an interactive shell at
  end-of-file with dash's words; `MAIL`, `MAILPATH` and
  `MAILCHECK` tell of new mail before the prompt (pelt#17).
  A job's text leaves a simple command's assignments out, as dash's
  (pelt#56). A `$'…'` whose bytes are not UTF-8 is refused as
  an expansion error rather than written as `?` (pelt#65).
  `tools/script-census` counts a declared coin (a line that flips for
  dash itself, `configure-sed`'s timestamp-resolution check) apart, and
  `--coins N` measures its flip rates; `--selftest` checks the verdict
  rules (pelt#28).
- Friendly interactive keys, opt-in with `set -o friendly`: Alt-./Alt-_
  insert spelled history words and cycle older entries; yank-pop through
  ten kills; character/word transpose, word case, grouped per-line undo,
  history ends, numeric arguments, mark/exchange, comment-and-accept and
  character search. PageUp/PageDown use readline's history ends. `bindings`
  and `bindings -l` are read-only live listings. Scripts, pipes and `-c`
  do not get these keys; `--posix` is a hard disable. The complete census
  and measured reference differences are in `docs/KEYS.md`.
- The stty quit character clears pending editor input without a signal,
  status change or trap of its own. Vi `_` keeps quoted history words.


- `pwd` rejects unknown options with status 2 while accepting `--` and
  grouped `-L`/`-P`. `cd -e` is accepted and, with `-P`, reports failure
  to resolve the new physical directory. `printf` prints the converted
  prefix of an invalid integer operand while preserving its diagnostic
  and status 1, including signed, octal and hexadecimal constants.
  These three fixes adopt proposed diffs, with additional option and
  numeric-prefix checks (pelt#16).
- The notice5 probe puts its final status on a separate input line, so
  here-document delimiters in rows 9 and 10 remain complete (pelt#59).
- The background-subshell RSS check retains its 100 B/turn allowance and
  10,000/20,000 turns, with 256 KiB more allocator/runner slack after
  repeated same-head measurements (pelt#60).

- Forked command substitutions release each temporary read chunk after its
  bytes reach the capture. A reusable 64 KiB staging buffer keeps the read
  region separate from the longer-lived output buffer; multi-chunk byte
  integrity and the substitution's exit status are covered by the corpus.

- `jobs` reuses its listing and releases listing scratch after each call;
  an empty literal query no longer copies an expansion string each time
  (pelt#45). Redirected brace groups, `if` and `while` commands apply
  their redirections directly from the syntax tree instead of keeping a
  temporary list per turn (pelt#54).
- In a `set -m` script, an ended single-process background job gives its
  process entry back while retaining its status and notice; jobs started
  repeatedly from one syntax node share its rendered command text.
  Foreground pipelines retain their per-process status readers (pelt#46).
- Complete commands in sourced interactive input tell and release ended
  jobs before the next complete command, as dash does. A `wait` does not
  itself release a job within the same complete command (pelt#55).
- A simple command's signal-end notice follows its redirected standard
  error. An optimized one-command subshell's notice remains outside its
  redirections and output capture, as a forked subshell's does (pelt#53).
- An invalid `trap` option ends a non-interactive shell with status 2;
  refused built-in writes report an error and status 1 even when the
  refusal is not EPIPE (pelt#28; the script-census timing coin remains).

- **The fork** (wolf 0.2.34 / lupin 0.1.55, the eighth pin;
  pelt#34). On a host whose `os_fork` forks, a subshell `( … )`, a
  command substitution, every list after `&` (a built-in's too) and
  every pipeline stage pelt runs itself are processes, as dash's are:
  the stages of a pipeline run together and an endless producer ends
  when its reader leaves; `( … ) &` and `{ …; } &` run beside the shell
  with a live `$!`; with job control a pipeline with such a stage, and a
  foreground `( … )`, are jobs Ctrl-Z stops and `fg` continues. The
  child sets caught traps back to the default and keeps ignored ones,
  empties the job table, closes what is not its own and ends by
  `os_exit`; a program that is its last command takes its place. A
  `( cmd )` or `$( cmd )` of one simple command the fast path finishes
  still runs in the shell. A subshell's own redirections, and those of
  braces that hold it alone, are its process's: the shell's word that a
  signal ended it, a trap's action run meanwhile and Ctrl-Z's notice go
  to the shell's own descriptors, and a failed one is the subshell's
  status, which `set -e` acts on. `$(trap)` alone lists the shell's
  traps (pelt#17). `$$` is the shell's pid in every subshell. The
  checked machine (`os_fork` answers `unsupported`) runs
  every shape in process as before.
  The three census scripts that read a decompressor's status through a
  pipeline stage, `xzgrep`, `zgrep` and `zdiff`, run as under dash (a
  Linux host's own copies; `tools/script-census` is not run again yet).
- `wait` for a job a poll reaped earlier answers its status without the
  signal's notice, as dash (pelt#47).
- `set -o autocd` is not taken inside a subshell, a command substitution
  or a pipeline stage, as bash 5.3 and zsh 5.9 refuse there (decided
  in #50); `eval` and a function body still take it.
- `set -o autocd`, off by default (pelt#49). In an
  interactive shell a command whose name names a directory, with a slash
  (`src/sh`, `/usr/share/`) or found nowhere by command search (`..`,
  `child`), runs as `cd -- NAME`, with `cd`'s status and message; the
  command's other words are `cd`'s further operands, and a function named
  `cd` is called when one is defined. A function, built-in or program of
  that name still runs; a file or a missing path keeps its answer (126,
  127); a name that is no directory still reaches
  `command_not_found_handle`. `set -o` and `set +o` list it; `pelt -o
  autocd` starts with it on. A shell that is not interactive ignores it,
  as bash ignores `shopt -s autocd` there. Unlike bash, pelt does not
  write `cd -- NAME` before it changes directory, its `cd` takes the
  first of several operands where bash's refuses them (`DIR a b` goes
  to `DIR`), and `command DIR` still cannot be run (126) where bash and
  zsh change directory.

## History, by wolf release (moved from the README on 2026-10-22)

The README used to carry pelt's whole record as one paragraph per wolf
release. It is kept here unchanged, oldest first, so nothing is lost;
entries above this section are the record from now on.

the language and the plumbing run. `pelt -c 'string'` and `pelt script` parse the whole POSIX grammar and run simple commands, compound commands, functions, every expansion and the special built-ins; pipelines, every redirection form (`<`, `>`, `>>`, `<>`, `>|`, `n>&m`, `n<&m`, `n>&-`, here-documents), `cd`, `&` and `wait`, and command substitutions that run programs — matching `dash` on a differential corpus (`tests/diff/`). On wolf 0.2.27: `exec cmd` replaces the shell (the same process, measured by `tools/exec-witness`); a child's environment is exactly the exported variables, so `unset` reaches it; `trap` catches, ignores and resets a signal (five of them at that pin); a child a signal ended answers 128+N; and `$!` is a process id. Plain `pelt` (or `pelt -i`, or `pelt -s arg…`) is interactive when standard input and standard error are terminals: it prompts with `PS1` and `PS2`, reads a line, runs it, and loops until `exit` or Ctrl-D; Ctrl-C ends the program it is waiting for, or the loop it is running, and the prompt comes back. Typed sessions are compared with `dash -i` through a pseudo-terminal (`tests/session/`). A loop of commands, or a session at the prompt, keeps almost nothing per command (`tools/loop-rss`). Of 80 real scripts (`tools/script-census`: configure, automake and libtool helpers, git's test library, Debian and Alpine package and init scripts, small utilities), 76 run exactly as under dash, one more differs only where dash differs from itself, and the other 3 (xzgrep, zgrep, zdiff) need a process for a pipeline stage. On wolf 0.2.28, `umask` sets the process's file mode creation mask (octal or symbolic, `-S`), which every program pelt starts inherits, and a subshell's `umask` ends with the subshell. On wolf 0.2.29, `trap` catches, ignores and resets every signal POSIX lets a program catch, by name or by the host's number, and leaves alone a signal the shell was started ignoring; `$$` and `PPID` are the process's ids on every host; and `kill` is built in (`-s`, `-signal`, `-0`, `-l`, job ids). On wolf 0.2.30, the line editor takes the window's width from the terminal and draws the line again when the window is resized, waits for a key or a signal without waking (an idle prompt costs nothing), honours the erase, kill, interrupt, end-of-file, word-erase and literal-next characters `stty` set, and lets Ctrl-S, Ctrl-Q, Ctrl-V and Ctrl-O reach it. Tab completes a command name (built-ins, reserved words, functions, programs on `PATH`), a file name (relative, absolute or under `~`, quoted so the shell reads it back as itself) or a variable's name (after `$` and `${`); several names complete to what they share, and a second Tab lists them in columns sized to the window. Ctrl-V then Tab types a tab. Aliases are substituted as the shell reads (`alias`, `unalias`, a value ending in a blank, no recursion), `$'…'` quotes with its escapes, `set -o pipefail` gives a pipeline its rightmost failure, `type` and `command -v`/`-V` say what a name is, a utility once found on `PATH` is remembered until `PATH` changes (`hash`), `command -p` searches a standard `PATH`, `read -d` reads to a delimiter, and `sh -ec 'string'` and its kin read their options as dash does. On wolf 0.2.32, an interactive pelt has job control (`set -m`, also in a script): each pipeline of programs runs in a process group of its own and is handed the terminal, Ctrl-Z stops it, `jobs` (`-l`, `-p`), `fg` and `bg` take every job id (`%n`, `%+`, `%-`, `%string`, `%?string`), a job's ending or stopping is told before the next prompt (at once with `set -b`), `kill` reaches a job's group, `kill 0` and `kill -- -N`, `wait` is cut short by a trapped signal, and `exit` with stopped jobs warns once. A subshell, `{ …; } &` and a pipeline stage pelt runs itself are not processes yet, so they are not jobs. An interactive pelt calls a function named `command_not_found_handle` (bash's name) when a command's name is found nowhere: with the command's words as its operands and its redirections around it, in the shell's own environment, so a `cd` there moves the shell (the jump `lope init pelt` defines), and never from inside itself; its status is the command's, and a 127 is said as pelt's usual not-found (pelt#42). A script never calls it. With `set -o autocd` (off by default; `pelt -o autocd` too, and `set +o autocd` turns it off), an interactive pelt runs a command whose name names a directory, with a slash (`src/sh`, `/usr/share/`) or found nowhere (`..`, `child`, `"my dir"`), as `cd -- NAME`: `cd`'s status and message, the command's other words `cd`'s further operands, a function named `cd` called when there is one; a function, built-in or program of that name still runs, a file or a missing path keeps its answer, a name that is no directory still goes to `command_not_found_handle`, and a script ignores the option (pelt#49). A script reaps the jobs it never waits for as the next one starts, so a loop of `cmd &` does not fill the host's process table, and each such job keeps two numbers of the shell's memory; `read` with a redirection, `eval`, `cd`, `command` and `umask` keep almost nothing per command (`tools/shape-rss`, pelt#39). With `set -m` in a script, a job's ending is told after the complete command it ended in, as dash tells it (pelt#41). A test harness whose case times out ends every process the case started, under `tools/syscall-census` too (`tools/reap-witness`, pelt#27).

What it does not do yet, each named with what it waits on in `tests/diff/PENDING.md` and `tests/session/PENDING.md`: without fork, a pipeline stage pelt runs itself (a built-in, a function, a compound command) runs to the end before the next stage starts, and a subshell has no process of its own; `trap` and `kill` know the signals POSIX names and no other (not linux's `IO`, `PWR` or the real-time ones), and `kill` cannot signal a process group; a byte that is not UTF-8 cannot reach a program; `test -r/-w/-x` read the mode bits for the shell's own ids rather than asking `access(2)`, so a read-only or `noexec` mount and ACLs are not seen; `wait` is not cut short by a trapped signal. The line editor (emacs keys, `set -o vi`) and the history (`fc`, a shared `HISTFILE` kept to `HISTSIZE`, Ctrl-R, vi `v`, `!` in `PS1`) are there; no job control. What pelt lacks is measured in [`docs/CENSUS.md`](docs/CENSUS.md) (POSIX clause by clause, 80 real scripts, the prompt, speed), and what comes next is [`docs/PLAN.md`](docs/PLAN.md).
