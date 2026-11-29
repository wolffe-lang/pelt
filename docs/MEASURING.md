# Measuring pelt's instruction counts

How a change that claims a speed effect is counted, and the rule that decides
which numbers judge it. The rule was written after two count falsifiers fired
on moves the changes did not make (pelt#166, pelt#169); pelt#170 has the
history.

## What is counted

The rows are loops of one command, run by `pelt -c`, at one variable: `:`,
an assignment, `i=$((i+1))`, `i=$((i+1+1+1+1+1+1+1+1))`, a longer arithmetic
expression, the status route's quoted test, unquoted words, a 64-byte
assignment, and the loop alone. Each row's user-mode instructions
(`perf stat -e instructions:u`, or `cpu_core/instructions/u` on a hybrid
host, performance cores only) are counted twice, interleaved with every other
binary of the same take and rotated. Two runs of a row must agree within
0.1%; on a quiet core they agree exactly. A row's figure is its marginal cost
a turn: its count minus the loop's, divided by the turns.

Instruction counts are exact and repeatable for one binary. They are not time.

## Why counts move without the change

The compiler decides inlining across the whole module. An edit anywhere can
change what is inlined in functions it does not touch, and the counts of rows
that never reach the edited code then move.

The first reading (2026-11-28, trunk 30f3492, Linux x86-64) counted base
beside three binaries that differ from it only by a function nothing calls
(the build drops it), and beside a real change that no counted row reaches.
Moves in instructions a turn, against base:

| row | base | uncalled function A | the same, renamed (D) | a larger body (E) | a change elsewhere |
|---|---|---|---|---|---|
| `:` | 973.1 | 0 | 0 | 0 | +1 |
| assignment | 6397.1 | +4 | −4 | +4 | +7 |
| `i=$((i+1))` | 10304.1 | +4 | −76 | +4 | +7 |
| eight `+1` | 15813.1 | +4 | −197 | +4 | +7 |
| long arithmetic | 20435.3 | +4 | −325 | +4 | +7 |
| quoted test | 2257.2 | 0 | 0 | 0 | +1 |
| unquoted words | 8628.2 | +3 | −17 | +9 | +31 |
| 64-byte assignment | 8437.7 | +4 | −1 | +4 | +7 |
| loop alone, per turn | 1228.3 | 0 | −1 | 0 | −1 |

Two kinds of noise show:
- **Jitter:** about ±1 on the status rows, up to 11 on the assignment and
  arithmetic rows, and up to 48 on the word rows.
- **One large flip.** Renaming the uncalled function flipped the word
  expander `xw` from 567 to 747 instructions, inlining its small helpers. That
  moved the arithmetic rows by 80 to 330.

The change that reaches no row fell outside the controls' span on every row.
Three controls do not span the jitter.

## The layout controls

A count take builds, in the same clone at the same path as base and head:
- **controls A, D and E:** base plus one function nothing calls, in
  `src/sh/exec.lu` (A), the same under another name (D), and A's name with a
  larger body (E). The three re-make different sets of functions;
- **the null control C:** base plus a comment. It must build to base's binary
  byte for byte.

Each control's corpus must give every row base's verdict. The controls are
counted interleaved with base and head in the same take, and reported beside
every row.

## The rule

1. **The judged count line** is the instruction counts and call sites of the
   functions the change edits, on x86-64, read from the same take's
   binaries.
2. **Every row's count is reported,** with controls A, D and E and the null
   control C beside it.
3. **A row is judged only** when its predicted move is well above the jitter
   measured here, and the same take's shapes show no flip in a function on
   that row's path.
4. **The arithmetic rows** (`i=$((i+1))`, eight `+1`, the long expression) are
   judged only when no sample in the take flips `xw`.
5. **The take carries the four controls:** four extra release builds, and
   their rows counted with the rest.

A plant that removes the change's effect must miss the judged lines in the
same take as the head. If a flip can void its row line, the freeze names a
second witness that inlining cannot void, and says which of the two judges
when both are readable.
