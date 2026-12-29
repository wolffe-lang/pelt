# The bash-core-1 surface

Status: planned, experimental and incomplete. The startup selector is available. The `bash-core-1.json` manifest names the evidence for each entry marked implemented. The presence of an entry never means the feature works.

This is the first of a series of named, finite surfaces that move pelt toward the documented behaviour of bash in a measured way. It is not a claim that pelt is bash.

## The language boundary

- **Startup.** The surface is selected at startup, with `pelt --bash-subset=bash-core-1`. It is off by default, in every kind of input.
- **Locked off.** An invocation named `sh` and the `--posix` option lock the surface off. A request for it that conflicts with either is rejected before any user code runs, whatever the order of the arguments. An unknown surface name fails before any user code runs, and two different surface names in one invocation are an error.
- **Input kinds.** When selected, the surface applies to a script file, to `-c`, to streamed input and to an interactive prompt.
- **Friendly mode.** The surface is independent of the friendly mode: neither implies the other.
- **Identity.** The program still identifies itself as pelt. It does not answer to the name bash, it sets no bash version variable, it reads no `.bashrc`, and it does not replace `/bin/bash`.
- **No implicit activation.** A script's `#!/bin/bash` line, a file name, an environment variable or a default startup file never selects the surface. A child shell that is a separate pelt process needs the flag itself; a forked shell context inherits the surface.
- **No mode switch.** There is no command that turns the surface on or off in the middle of a script.
- **Oracle.** The reference is bash 5.3.20-1 in its default mode, not `--posix`. The older differential corpus, recorded against dash and `bash --posix`, is unchanged and still decides the behaviour of pelt when the surface is off.
- **Locale.** The first gates run in the C locale. UTF-8, locale and invalid-byte behaviour is covered separately, and no claim about arbitrary bytes follows from this surface.
- **Regular expressions.** `=~` searches C-locale extended regular expressions and writes captures to `BASH_REMATCH`. The [regex limits](../../../docs/BASH-DIFFERENCES.md) spell out the supported syntax and bounded matcher.

## Limits beyond the first surface

- Loadable GNU C builtins and the GNU builtin module ABI are out of scope.
- Bash restricted and privileged modes are out of scope.
- There is no promise about undocumented behavior such as the exact RANDOM stream or associative array traversal order.
- Historical bash compatibility levels are not planned.
- Full Readline compatibility is not planned.
- Pelt will not automatically import functions from the environment. An explicit opt-in may be considered later.

## How the surface is measured

Three reports are published together for each version and none replaces another: a differential corpus recorded against the default-bash oracle, a published ledger of known differences (`docs/BASH-DIFFERENCES.md`), and an executed census number counted from real runs, never from a scanner's forecast. Until those reports exist for a version, no compatibility figure is claimed for it.

## The surface list

The manifest holds exactly these entries, once each. A change that adds, removes or renames one changes this list and the manifest together.

| Feature | What it covers | Status |
|---|---|---|
| `local.scalar-scope` | Scalar local NAME=VALUE with dynamic scope and restore on return | implemented |
| `local.bare-default` | Bare local NAME as default bash records it, in the selected surface only | implemented |
| `source.scalar` | Execute a file in the current shell, including its arguments, search and return status | implemented |
| `assign.scalar-append` | Append text to a scalar assignment, preserving assignment-word expansion and scope | implemented |
| `special.seconds` | Read the elapsed seconds counter, reset it by assignment and remove its special meaning by unsetting it | implemented |
| `special.random` | Read a bounded random sample and restart a sequence by assignment | implemented |
| `expand.scalar-substring` | Extract scalar and positional substrings, including arithmetic and negative offsets | implemented |
| `builtin.echo` | Print backslashes literally by default and honor Bash's echo escape and newline options | implemented |
| `redir.here-string` | Here strings supply one unsplit expansion followed by a newline on the selected descriptor | implemented |
| `expand.scalar-replacement` | Replace matched text in a scalar, including first, global, anchored and quoted replacement forms | implemented |
| `expand.scalar-indirection` | Use the value of a scalar as the name of a scalar or positional parameter | implemented |
| `printf.shell-quote` | Bash printf percent-q quotes a scalar so that it can be read back as one shell word | implemented |
| `expand.brace-list` | Expand comma-list braces in ordinary words, including nested lists, while preserving quoted or escaped braces | implemented |
| `arith.command` | Bash arithmetic commands evaluate a scalar expression and return a truth status | implemented |
| `arith.for` | Bash C-style arithmetic for loops use scalar init, condition and step expressions | implemented |
| `arith.operators` | Bash scalar arithmetic supports increment, decrement, power and comma operators | implemented |
| `arith.bases` | Bash base-qualified integer tokens use digits appropriate to bases 2 through 64 | implemented |
| `conditional.scalar-arithmetic` | Basic Bash conditional numeric comparisons evaluate scalar arithmetic operands | implemented |
| `array.indexed` | Sparse indexed arrays: element and compound assignment, holes, scalar promotion, element zero | implemented |
| `array.element` | Assign and read sparse indexed elements, using element zero as the scalar value | implemented |
| `array.index-expression` | Use the shell arithmetic evaluator in indexed subscripts, including negative offsets and side effects | implemented |
| `array.indexed-append` | Append to indexed lists, individual elements and element zero | implemented |
| `array.indexed-keys` | Enumerate indexed keys in numeric order | implemented |
| `array.index-operators` | Evaluate scalar updates, comma, exponentiation and base-qualified integers in indexed subscripts | implemented |
| `conditional.indexed-elements` | Expand indexed elements in conditional operands and skip unevaluated subscripts | implemented |
| `array.indexed-slice` | Slice sparse indexed values by key and count or take a substring of one element | implemented |
| `array.indexed-unset` | Remove an indexed element, clear its siblings or unset the binding | implemented |
| `array.indexed-nounset` | Distinguish missing from empty indexed elements under nounset and guard expansions | implemented |
| `array.indexed-readonly` | Protect all members of indexed arrays with readonly -a or declare -ar | implemented |
| `array.indexed-export` | Keep the export attribute on the binding without handing an indexed array to programs | implemented |
| `array.indexed-list-guards` | Use alternate and default words for indexed @ and * lists | implemented |
| `array.implicit-declaration` | Infer indexed bindings from local and declare compound assignments without -a | implemented |
| `array.associative` | Associative arrays with string keys, no empty key, kind errors, scope | planned |
| `array.subscript-arith` | Arithmetic inside subscripts and slice offsets: side effects, radix, errors | planned |
| `array.compound-list` | Compound assignment lists, explicit indices and keys, alternating key and value lists | planned |
| `array.append` | a+=(...), a[i]+=word, associative a[key]+=word, element-zero append on an array | planned |
| `array.values` | Value expansions ${a[k]}, ${a[@]}, ${a[*]} with quoted field rules | implemented |
| `array.keys` | Key expansions ${!a[@]} and ${!a[*]}, numeric order and associative order | planned |
| `array.length` | ${#a[@]}, ${#a[*]}, ${#a[k]} | implemented |
| `array.guards` | Default, alternate, error and assignment forms and nounset on arrays | planned |
| `array.trim` | Prefix and suffix trimming applied to array elements and whole arrays | planned |
| `array.slice` | Slices ${a[@]:off:len} and element-string slices; whole associative slices recorded as manual-undefined | planned |
| `array.unset` | unset a, unset 'a[k]', unset -v on array targets | planned |
| `array.declare-a` | declare -a and local -a | implemented |
| `array.declare-A` | declare -A and local -A, with -A taking precedence over -a | planned |
| `array.declare-p` | declare -p array display and reusable output | implemented |
| `array.readonly` | readonly and declare -r on arrays | planned |
| `array.declare-g` | declare -g for explicit array scope | planned |
| `read.array` | read -a, including -r, -d and -u FD with -a | implemented |
| `mapfile.basic` | mapfile and readarray as synonyms, default MAPFILE, clearing, no-subshell binding | implemented |
| `mapfile.opt-d` | mapfile -d delimiter, empty for NUL | planned |
| `mapfile.opt-n` | mapfile -n count | planned |
| `mapfile.opt-O` | mapfile -O origin | planned |
| `mapfile.opt-s` | mapfile -s skip count | planned |
| `mapfile.opt-t` | mapfile -t delimiter removal | implemented |
| `mapfile.opt-u` | mapfile -u FD | planned |
| `mapfile.opt-C` | mapfile -C callback | planned |
| `mapfile.opt-c` | mapfile -c quantum | planned |
| `special.pipestatus` | PIPESTATUS | implemented |
| `special.time` | `time` before a pipeline, and TIMEFORMAT | implemented |
| `special.bash-source` | BASH_SOURCE | implemented |
| `special.funcname` | FUNCNAME | planned |
| `special.bash-rematch` | BASH_REMATCH, filled by =~ | implemented |
| `conditional.basic` | [[ ]] compound command, test primaries and file tests | implemented |
| `conditional.nosplit` | No word splitting and no pathname expansion inside [[ ]] | implemented |
| `conditional.pattern` | ==, = and != as patterns, quoted parts literal, and standalone @(...) alternatives on the right | implemented |
| `conditional.boolean` | &&, ||, !, grouping, short circuit and precedence | implemented |
| `conditional.arithmetic-operands` | Arithmetic operands of [[ ]] through the array-context evaluator | planned |
| `conditional.regex` | =~ as ERE search, status 2 for an invalid expression, quoted parts literal | implemented |
| `procsub.input` | <(list) | implemented |
| `procsub.output` | >(list) | implemented |
| `procsub.redirect` | < <(list) and the other redirect forms of the two | implemented |
| `procsub.mapfile` | Feed redirected process substitution into indexed mapfile, preserving empty lines | implemented |
| `procsub.status` | Async process substitution identity, explicit wait, and early exit | implemented |
| `builtin.ulimit-core` | Read and set core-file limits with `ulimit -c` | implemented |
| `builtin.export-function` | Export designated shell functions to Bash child processes | planned |
| `builtin.bypass` | Invoke an existing shell builtin even when a function shadows it | implemented |
| `type.class-and-path` | Classify command lookup with type -t and report executable paths with -p and -P | implemented |
| `printf.assign` | Assign formatted output to a shell variable or indexed element with printf -v | implemented |

## Later surfaces

`bash-core-2` through `bash-core-9` are planning names, each cumulative on the one before. They are not switches that exist, and they promise nothing yet.
