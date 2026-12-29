# Differences from Bash

Pelt enables its recorded Bash subset only with `--bash-subset=bash-core-1`. The default, `--posix`, and invocation as `sh` do not enable it. The subset is not a Bash replacement. The [surface list](../tests/bash/surfaces/bash-core-1.md) distinguishes implemented forms from planned work; the [recorded cases](../tests/bash/README.md) use the C locale.

## Scalar arithmetic and conditionals

- `(( expression ))` runs as a command and succeeds when its scalar result is nonzero.
- `for (( init; condition; step ))` supports the normal `break` and `continue` commands.
- Scalar arithmetic supports prefix and postfix `++` and `--` on names, right-associative `**`, and comma sequencing. Base-qualified integers such as `16#ff` accept bases 2 through 64.
- Basic `[[ ]]` supports scalar string, file and numeric tests and short-circuit logic. Its operands are not split or pathname-expanded. An unquoted standalone `@(a|b)` works on the right of a pattern comparison; that does not enable general extglob.

Do not rely on incrementing grouped expressions or array elements, or on recursively evaluating expression-valued scalars. `**=`, `let`, and `$[...]` are outside the recorded scope.

### Regular expressions in `[[ ]]`

In selected Bash mode, `[[ value =~ pattern ]]` searches for the
leftmost-longest whole match using C-locale extended regular expressions.
Quote any part of the right operand to match that part literally; an
unquoted variable expansion can supply a pattern. Use `^` and `$` to
require a whole-string match. The operands are not split or globbed.

On success, `BASH_REMATCH[0]` holds the whole match, and successive
indices hold the parenthesized groups. A nonparticipating group has an
empty value. A valid miss returns 1 and clears the previous captures.
A bad or unsupported expression reports an error, returns 2 and leaves
previous captures intact. A skipped operand is neither expanded nor matched.
Untrapped Ctrl-C interrupts the matcher at an interactive terminal.

Subexpression ties follow the recorded Bash behavior, not the POSIX rule
that prefers the longest earlier subexpression. On `abcd`, the expression
`(a|ab)(c|bcd)(d*)` captures `a`, `bcd`, and the empty string; POSIX
subexpression priority would choose `ab`, `c`, and `d`.

GNU word and space escapes, ERE backreferences, collating and equivalence
classes, shortest-match repetition, and Perl syntax are not implemented.
`nocasematch`, non-C locales, and shadowing or protecting `BASH_REMATCH`
are outside the recorded compatibility claim. A capture that splits a
UTF-8 character cannot be stored as a shell string and is refused.

The matcher names the exceeded resource limit and returns 2 rather than
reporting no match. Quoting markers count toward the marked pattern size.
A capture grid depends on the size of the compiled program and the width
of the whole match. The Linux boundary witnesses measured each arm below;
these are observed CPU milliseconds, wall milliseconds, and whole-process
peak KiB, not timings or memory guarantees for arbitrary subjects.

| Limit | Ceiling | At or below: CPU / wall / peak | Just above: CPU / wall / peak |
|---|---:|---:|---:|
| Marked pattern bytes | 65,536 | 22.336 / 22.783 / 26,356 | 14.097 / 15.128 / 15,228 |
| Bracket classes | 4,096 | 5.075 / 5.515 / 15,228 | 4.718 / 5.548 / 15,228 |
| Expanded instructions | 65,536 | 3.843 / 4.370 / 15,228 | 3.135 / 3.329 / 15,228 |
| Compiler tasks | 1,048,576 | 3.845 / 4.463 / 15,228 | 3.509 / 4.464 / 15,228 |
| Capture grid vertices | 33,554,432 | 8.376 / 8.649 / 24,776 | 4.215 / 4.451 / 15,228 |
| Active capture path frames | 524,288 | 39.470 / 40.398 / 30,196 | 40.469 / 41.613 / 30,108 |

The 4 KiB `(a|aa)+` witness with a failed anchored search took 1.589 ms CPU;
the successful search, including its captures, took 2.053 ms CPU. A separate
terminal take returned to the prompt with status 130 after Ctrl-C.

## Indexed arrays in `bash-core-1`

Use `pelt --bash-subset=bash-core-1` for these examples. In default mode, with `--posix`, or when invoked as `sh`, pelt does not enable indexed arrays.

```sh
a=([3]='two words' [8]='')
a+=(last)
printf 'keys: %s\n' "${!a[*]}"
printf 'count: %s\n' "${#a[@]}"
printf '<%s>\n' "${a[@]}"
```

The keys are `3 8 9`. There are three members, including the empty string at index 8. Quoted `"${a[@]}"` passes one argument per member. Quoted `"${a[*]}"` passes one argument joined with the first character of `IFS`. Without quotes, values can split into fields or match filenames.

- `$a` reads index zero, not the first populated index. Assigning to `a[3]` preserves a previous scalar at zero. `a[i]+=word` appends text to one member, while `a+=(word)` adds a member after the highest index.
- Subscripts use arithmetic. `-1` refers to the highest index. In `"${a[@]:4:2}"`, the offset is a key and the length counts members: the example yields the values at 8 and 9. `"${a[3]:1:2}"` instead takes a substring of one value.
- `unset 'a[3]'` removes one member. The quotes prevent filename expansion. `unset a` removes the whole binding. With `set -u`, a missing element is an error when read directly. Use `"${a[3]-fallback}"` for a missing element or `"${a[3]:-fallback}"` for a missing or empty one.
- Under `set -u`, macOS Bash 3.2 fails on `"${a[@]}"` when the array is empty. For portable scripts, use `${a[@]+"${a[@]}"}` to pass its members as separate arguments.
- `declare -a` and `local -a` can introduce a function-local array. `declare -p a` prints a reusable declaration. `readonly -a` protects the whole binding. `export a` marks the array but does not pass its members to a new program.
- `read -r -a fields < input` splits one line using `IFS`. `mapfile lines < input` and `readarray lines < input` keep the line endings. Add `-t` to remove the terminating newline from each line. Without a name both commands use `MAPFILE`.

The [recorded cases](../tests/bash/README.md) cover indexed arrays in the C locale. They do not establish support for associative arrays, namerefs, `declare -g`, or other `mapfile` options. In `[[ ]]`, use an explicit expansion such as `[[ ${a[i]} -eq 7 ]]`. The cases do not cover `[[ -v a[i] ]]` or bare array references in arithmetic. See the [surface list](../tests/bash/surfaces/bash-core-1.md) for the individual forms.

## Process substitution

`<(list)` gives a command a path to read the list's output. `>(list)` gives it a path for writing to the list's input. The path uses `/dev/fd` and an anonymous pipe; it is not a file to save and reopen after the consuming command returns. Pelt does not use a named-pipe fallback on hosts without the required support.

```sh
while IFS= read -r line; do
    printf '<%s>\n' "$line"
done < <(printf 'one\ntwo\n')

printf 'to the reader\n' > >(cat)
wait "$!"

mapfile -t lines < <(printf 'red\n\nblue\n')
printf '<%s>\n' "${lines[@]}"
```

The shell does not wait for the inner command just to start the foreground command. The foreground and inner commands have separate statuses. Use the saved `$!` with `wait` when the status of the last process substitution matters. An early close by the reader can end its writer with `SIGPIPE`.

## Formatted assignment

In Bash mode, `printf -v name format [arg ...]` saves the formatted bytes
instead of writing them to stdout. It preserves trailing newlines and stores
only the bytes before the first NUL. It can update the visible local binding,
index zero of an array, or a member such as `'a[i+1]'`. An invalid name or a
missing operand returns 2; a readonly target returns 1 without changing it.
If formatting returns 1, the text produced up to that point is still assigned.
Quote an indexed target to prevent pathname expansion. The supported formats,
array kinds, and shell string representation do not change.

In default and POSIX mode, `-v` is still a literal format, not an option.

## Command classification

In Bash mode, `type -t` reports `alias`, `keyword`, `function`, `builtin` or
`file`. `type -p` prints only a file selected by ordinary lookup. A name
found as an alias, keyword, function or builtin succeeds without printing a
path. `type -P` looks for a file even if another kind of command has that
name. A miss in these forms is silent and makes the final status 1. Paths
already in the command hash still count; a query does not populate it.

`type -a` and `-f` are not implemented. In particular, Bash's verbose `-a`
prints canonical function definitions, not just names and classifications.
The original plain `type` display is unchanged. Pelt recognizes its own
keywords and aliases; Bash itself requires `expand_aliases` in scripts for
these alias lookups. None of the new options is enabled in POSIX mode.

## Calling a shadowed builtin

In Bash mode, `builtin name [arg ...]` calls a builtin directly, without
looking up a function, alias or executable of that name. It returns the
builtin's status. No name succeeds, an unknown name returns 1, and an
invalid option returns 2. Use `--` to end option parsing. Only builtins
pelt provides are available; this does not add Bash's other builtins or
change which syntactic forms are parsed as declarations. In POSIX mode,
`builtin` remains an ordinary command name subject to normal lookup.

## Exporting a function

In selected Bash mode, `export -f NAME` passes a named function to Bash child
processes. `export -nf NAME` removes that mark without changing the function.
`unset -f NAME` removes both. A redefinition keeps the mark, and a same-name
scalar and its export mark remain independent. Pelt never imports functions
from the environment, even in selected mode. The default, `--posix` and `sh`
modes still reject `export -f`.

A body must be available as one faithful slice of the parsed definition. An
alias-expanded body or a here-document ending outside that slice is refused
rather than exported with changed meaning. If an exported function is
redefined with such a body, children are not given the old definition.
Function export listing with `export -pf` is not implemented. The kernel's
execution limits still apply when a child is started.

## Timing a command

In selected Bash mode, `time` before a pipeline prints on the shell's standard error how long it took and the processor time it used. The pipeline can be a built-in, a group or a loop, and its status is kept. `time -p` prints the POSIX form. `time` alone prints figures for nothing.

`TIMEFORMAT` sets the form: `%R`, `%U` and `%S` are the real, user and system time in seconds, `%P` is the processor time as a percentage of the real time, and `%%` is a percent sign. A digit after the `%` gives the number of decimals, up to six, and an `l` prints minutes too. An empty value prints nothing.

The processor time is that of the shell and of the children it waited for between the two readings, so a background job that is waited for meanwhile is counted too. A system that keeps no processor times gets a message and no figures. In the default mode, with `--posix` and as `sh`, `time` is an ordinary command name.

## Other limits

In selected mode, `ulimit -c` reads or sets core-file limits on hosts that supply them. It does not cover other resources such as `ulimit -n`. `PIPESTATUS` records raw foreground stage statuses in stage order, independently of `pipefail` and `!`. A simple command leaves one entry.

The recorded brace forms are comma lists, not sequences. Pelt does not promise Bash's exact `RANDOM` sequence. Associative arrays, `EPOCHREALTIME`, `PROMPT_COMMAND`, and timed `read -t` remain outside this subset. These limits do not turn differential test failures into passes.

## Difference ledger

This ledger tracks differences between pelt and Bash 5.3.20 in its default mode. Planned investigations are not measured results. The machine-readable entries are in [`tests/bash/differences.json`](../tests/bash/differences.json).

An entry stays on this page until it is fixed, and a known difference never turns its test green or leaves the denominator of the reports.

| Entry | Surface | What is known |
|---|---|---|
| `assoc-order` | bash-core-1 | The manual does not specify the order in which an associative array enumerates its keys. Pelt will record bash's observed orders and say plainly which inputs they cover. |
| `locale-limits` | bash-core-1 | The first gates run in the C locale. UTF-8 and invalid-byte behaviour is separate. |
| `regex-engine` | bash-core-1 | C-locale ERE search and captures are recorded; GNU extensions and other excluded regular-expression syntax are not implemented. |
| `shell-identity` | bash-core-1 | `bash --version` identifies GNU bash; `pelt --version` identifies pelt. This is deliberate. |

The surface itself is described in `tests/bash/surfaces/bash-core-1.md`.
