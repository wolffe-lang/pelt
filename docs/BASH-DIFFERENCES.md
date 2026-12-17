# Differences from Bash

Pelt enables its recorded Bash subset only with `--bash-subset=bash-core-1`. The default, `--posix`, and invocation as `sh` do not enable it. The subset is not a Bash replacement. The [surface list](../tests/bash/surfaces/bash-core-1.md) distinguishes implemented forms from planned work; the [recorded cases](../tests/bash/README.md) use the C locale.

## Scalar arithmetic and conditionals

- `(( expression ))` runs as a command and succeeds when its scalar result is nonzero.
- `for (( init; condition; step ))` supports the normal `break` and `continue` commands.
- Scalar arithmetic supports prefix and postfix `++` and `--` on names, right-associative `**`, and comma sequencing. Base-qualified integers such as `16#ff` accept bases 2 through 64.
- Basic `[[ ]]` supports scalar string, file and numeric tests and short-circuit logic. Its operands are not split or pathname-expanded. An unquoted standalone `@(a|b)` works on the right of a pattern comparison; that does not enable general extglob.

Do not rely on incrementing grouped expressions or array elements, or on recursively evaluating expression-valued scalars. `**=`, `let`, and `$[...]` are outside the recorded scope. `=~` and `BASH_REMATCH` remain planned.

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

## Other limits

The recorded brace forms are comma lists, not sequences. Pelt does not promise Bash's exact `RANDOM` sequence. Associative arrays, outbound function export, `time` and `TIMEFORMAT`, `EPOCHREALTIME`, and `ulimit` remain outside this subset. These limits do not turn differential test failures into passes.

## Difference ledger

This ledger tracks differences between pelt and Bash 5.3.20 in its default mode. Planned investigations are not measured results. The machine-readable entries are in [`tests/bash/differences.json`](../tests/bash/differences.json).

An entry stays on this page until it is fixed, and a known difference never turns its test green or leaves the denominator of the reports.

| Entry | Surface | What is known |
|---|---|---|
| `assoc-order` | bash-core-1 | The manual does not specify the order in which an associative array enumerates its keys. Pelt will record bash's observed orders and say plainly which inputs they cover. |
| `locale-limits` | bash-core-1 | The first gates run in the C locale. UTF-8 and invalid-byte behaviour is separate. |
| `regex-engine` | bash-core-1 | `=~` and `BASH_REMATCH` wait for a regular-expression engine audit. |
| `shell-identity` | bash-core-1 | `bash --version` identifies GNU bash; `pelt --version` identifies pelt. This is deliberate. |

The surface itself is described in `tests/bash/surfaces/bash-core-1.md`.
