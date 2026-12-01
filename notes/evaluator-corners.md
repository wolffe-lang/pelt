# The evaluator's corners and the depth of a call

What this change fixed, what it measured, and what it left undone.
Sources: POSIX.1-2024 XCU 2.5.3 (LINENO) and 2.6.4 (arithmetic
expansion), XCU 1.1.2.1, which makes ISO C's section 6.5 the rule for
arithmetic expressions, and black-box runs of the oracle image's dash
0.5.13.4 and bash 5.3.20 `--posix` (`tests/diff/ORACLE`). No shell's
source was read.

## Prediction

Written and committed before any row was recorded: `af383ab`, amended
once in `e3b02da` before the recording, when the floor rule as first
written gave no depth for the native tier. Its packing check stopped a
first head that also carried the LINENO fix; that fix is held (below).
Two predictions missed as worded, where the ceilings were predicted not
to move: the native tier's else-chain depth rose (16,620 to 40,000 and
more), as the change's own description said it would; and the release
tier's depth for nested parentheses fell by about 5%, which the
description did not foresee (the cost is under the fix below).

## Fixed

### The third operand of `?:` (pelt#178)

ISO C reads `c ? a : b` with a conditional expression as its third
operand, so `0 ? 4 : y=3` is `(0 ? 4 : y) = 3`, whose left side is not a
variable. dash and bash refuse it whichever operand the condition picks.
pelt read the third operand as an assignment, so it assigned `y` when
the condition was false and accepted the text when it was true. Both
third-operand reads in `cond_expr` now take a conditional expression,
and what is left over is the evaluator's syntax error. The middle
operand is unchanged (`1 ? y=3 : 4` assigns in all three shells), and
so is an assignment in parentheses (`0 ? 4 : (y=3)`). An else-chain
(`0 ? 0 : 0 ? 0 : …`) now recurses through one function a level rather
than two.

The cost, on the release tier only: nested parentheses in arithmetic
reach about 5% less deep. The third operand is now a call of `cond_expr`
in its own tail, which the release backend turns into a loop, and the
whitespace test's constant mask is then kept in a saved register across
that loop. That makes `cond_expr`'s frame 16 bytes larger, and its frame
is on the stack at every level of parentheses (`primary`, `cond_expr`,
`binary` and `unary` stay; `assign_expr` jumps to `cond_expr` and does
not). No other frame on that path changed. At an 8 MiB stack (bytes;
depths are the deepest bisection step that completed, to 1%):

| release tier | `cond_expr` frame | frames a level | nested parentheses |
|---|---|---|---|
| Linux x86-64, before / after | 64 / 80 | 272 / 288 | 30,625 / 28,906 |
| macOS arm64, before / after | 80 / 96 | 352 / 368 | 23,750 / 22,656 |

The native tier keeps the same depth for parentheses (8,281 on Linux
x86-64, before and after). Every other depth in the table below is
unchanged by the fix on both tiers, but for the native else-chain, which
rose. bash --posix stops at 15,335 levels of parentheses; dash went past
20,000, the most it was asked for.

Rows: `arith/ternary_else_assign` (red before the change),
`arith/ternary_else_pins` (green before and after), and the selftest's
two refusals.

## Found, fixed, and held: a bare LINENO in arithmetic (pelt#177)

pelt expands `$LINENO` when asked and never stores it, so the evaluator,
which reads names from the variable table, finds no LINENO and answers 0.
XCU 2.6.4 asks that `$((x))` and `$(($x))` give the same value for a
variable holding an integer. The fix is small: `var_value` answers the
current line for the name LINENO before it looks in the table, and after
an assignment to LINENO follows bash --posix (the line), as `$LINENO`
already does; dash keeps the value assigned, and XCU 2.5.3 allows either.

It is not in this change. Its added instructions (`var_value` grows from
83 to 107 in the compiler's intermediate form, its two callers by 3)
change how the release build packs the arithmetic evaluator into compile
units at the current toolchain pin: on macOS arm64 the evaluator's hot
group splits three ways, and its whitespace helper goes out of line in
four functions. That is the split `docs/MEASURING.md` records as costing
the long arithmetic rows hundreds of instructions a turn. The fix returns
on a pin that keeps hot call cycles in one unit (wolf-lang#1253), where
the packing is checked again. Its rows are recorded and pending on
`lineno-arith`: `arith/lineno_bare`, `param/lineno_arith_function`,
`param/lineno_assigned`.

## Measured, not fixed

### How deep a call can go

The deepest recursion that completes at an 8 MiB stack (trunk
`b103a69`, macOS arm64; the oracle image on Linux x86-64 for dash and
bash):

| shape | pelt release | pelt native | dash | bash --posix |
|---|---|---|---|---|
| a function calling itself | 1,216 | 144 | 10,671 | 5,230 |
| the same through `eval` | 580 | 77 | 5,385 | 3,189 |
| a file sourcing itself with `.` | 1,060 | 119 | 6,007 | 3,986 |
| arithmetic in nested parentheses | 23,634 | 8,048 | 20,000 and more | 15,335 |
| `?:` nested in its third operand | 40,000 and more | 16,620 | 20,000 and more | 20,000 and more |

Nesting written into a script is not affected: subshells, brace groups
and `if` nested 3,000 deep, and and-or lists of 100,000 commands, all
complete.

Each level of a shell call keeps about 6.5 KB of the release tier's
stack and about 57 KB of the native tier's. On macOS arm64 most of it is
a few frames that stay on the stack at every level (release / native,
bytes): `run_simple` 2,320 / 10,288, `run_slow` 3,728 / 9,216,
`run_fields` 2,160 / 18,560; the native tier also keeps about 2 KB in
each small dispatch function (`run_list`, `run_andor`, `run_pipe`,
`run_if`, `call_body`). Part of the release frames is whole copies of
the shell state made at calls (wolf-lang#1235). Past its depth the
release tier ends with the runtime's `wolf-trap: stack-overflow`
(status 134); the native tier often ends by SIGSEGV with nothing
printed, because a frame larger than the one-page stack guard can step
past it (wolf-lang#1280, with a reproducer that does not use pelt).

Shrinking these frames means restructuring `run_simple`. At this
toolchain an edit there changes how the release build packs the
arithmetic evaluator into compile units, and moves arithmetic rows by
hundreds of instructions a turn (`docs/MEASURING.md`). That work waits
for a toolchain that keeps hot call cycles in one unit.

The depth rows run their recursion in the shell under test (`../sh`, the
harness's link to it) with its stack fixed at 8 MiB by `/bin/sh`'s
`ulimit -s` before the exec, since pelt has no `ulimit` yet. A host's
default stack, larger or smaller, cannot move a depth; where `/bin/sh` is
pelt the rows cannot run. With the harness started under a 64 MiB
default, the pinned deep row still fails for pelt and an unpinned copy
passes.

A floor row's depth is the largest of 10, 25, 50, 100, 250, 500, 1000,
2500 and 5000 that is at most a quarter of the smallest depth measured
at trunk on macOS arm64 across both tiers: 25 function levels, 10
through `eval`, 25 through `.`, 1,000 levels of arithmetic nesting. The
deep rows (3,000, 2,000 and 3,000) are depths both oracle shells
complete; each says how close bash's own limit is, so that a later
oracle image's limit is never read as pelt's.

Rows: `func/depth_floor`, `builtin/eval_depth_floor`,
`builtin/dot_depth_floor`, `arith/nesting_floor`; pending (call-depth)
`func/depth_deep`, `builtin/eval_depth_deep`, `builtin/dot_depth_deep`
(pelt#184).

### LINENO after unset, and over several lines

- After `unset LINENO`, dash and bash treat LINENO as an ordinary unset
  variable; pelt keeps expanding `$LINENO` to the line. A fix needs one
  more bit of shell state, and a new field in the shell state changes
  every whole-state copy and, at this toolchain, the codegen packing.
  Pending (`param/lineno_unset`, pelt#185).
- A command made only of assignments whose word runs onto a later line
  is given that later line by dash and bash, and its first line by pelt.
  Pending (`param/lineno_assign_only`, pelt#186).

## Checked, not changed

At this toolchain an edit to the evaluator can change how the release
build packs it into compile units. The change's record compares, base
against head, the codegen report's grouping of the evaluator's functions
and the out-of-line calls each makes, on macOS arm64 and on Linux x86-64:
the evaluator's hot group must stay in one unit, and the calls may differ
only in `cond_expr`, which now calls itself for its third operand where
it reached `assign_expr`. Functions outside the hot group may move
between units: at this head on macOS arm64 `binop` now shares one with
`ar_scan` (a build of the fix at an earlier commit paired it with
`parse_const` instead), and both are called out of line before and
after. The results and the reports' digests are in the pull request.
