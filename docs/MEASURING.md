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

A flip, for this rule, is a function on the row's path that calls a different
set of functions out of line than it does in base, or calls one of them from
a different number of call sites. A change in its size alone is not a flip.

## The second reading

The arithmetic bypass (2026-11-29, trunk 5289a82, Linux x86-64) was counted
with the same three controls, put on its base, beside the change and its
plant. The plant is the change with the bypass never taken. Moves in
instructions a turn, against base:

| row | base | A | D | E | the change | its plant |
|---|---|---|---|---|---|---|
| `:` | 973.1 | 0 | 0 | 0 | 0 | +1 |
| assignment | 6401.2 | +2 | +2 | +2 | 0 | +3 |
| `i=$((i+1))` | 10308.2 | +2 | +2 | +2 | −931 | −5 |
| eight `+1` | 15817.1 | +2 | +2 | +2 | −2,562 | +23 |
| long arithmetic | 20439.3 | +2 | +2 | +2 | −3,876 | −9 |
| quoted test | 2257.2 | 0 | 0 | 0 | 0 | +1 |
| unquoted words | 8658.2 | +6 | +15 | +6 | +6 | +1 |
| 64-byte assignment | 8441.7 | +2 | +2 | +2 | 0 | +3 |
| loop alone, per turn | 1228.3 | 0 | 0 | 0 | −1 | −1 |

No sample flipped `xw` this time. Each of the three controls flipped
`fast_shadow`, the fast path's executor, on the arithmetic rows' path: it now
calls a signal helper that it had inlined. The change and its plant both flipped six of the
arithmetic evaluator's functions, whose whitespace and token helpers moved in
or out of line.

Under the rule above, a flip in `fast_shadow` voids the arithmetic rows, so
none of the change's moves on them was judged. Yet the controls moved the arithmetic rows by
2 instructions a turn. The plant carries the evaluator's flips without the
bypass, and moved them by −9 to +23. The change moved them by −931 to
−3,876. The plant was judged instead by the second witness: the expander's
share of the profile samples, times the row's count.

## Open question: flips are the norm

Flips on a row's path are the usual case, not the exception:
- on x86-64, every control build in both readings flipped `fast_shadow`, six
  of six;
- on macOS arm64, the three controls of the second reading did the same.

A rule that voids a row on any flip therefore leaves the headline number of
every speed change reported and never judged. Most of these flips are small:
in the second reading the controls moved the arithmetic rows by 2. The one
large flip seen so far, `xw` in the first reading, moved them by up to 325.

A proposal, for a later decision and a later change. It is not applied to the
arithmetic bypass. Use the controls as the measure of noise, instead of
voiding:
- **A row is judged** when the head's move on it exceeds a stated multiple
  of the largest move any control makes on that row in the same take, and a
  stated floor where no control moves it. For example: three times, with a
  floor of 20 instructions a turn.
- **A flip no longer voids a row by itself.** The take's shapes are still
  reported beside the counts.
- **A plant is judged the same way:** its move must stay inside the same
  limit. A plant that carries the head's flips but not its effect then reads
  as no move.

With those example numbers, the long arithmetic row in the second reading
would have needed a move larger than 20, and the change's −3,876 would have
been judged against its band. Had a control flipped `xw` as D did in the
first reading (−325), the row would have needed more than 975.

The multiple and the floor must cover the jitter the controls miss. In the
first reading, a change that reached no row moved them by up to 31, outside
all three controls' span.

### Predicted bands have missed twice

The bands a change freezes come from a pilot reading at trunk. In the two
changes measured so far under this rule, they missed on the favourable side:
- **The arithmetic bypass** froze its per-call term from the expander
  helpers' static sizes, at 150 to 400 instructions a call. About 700 was
  measured.
- **The assignment-value bypass** froze its bands from the work its pilot
  charged, by call chain, to the functions it judged the change would
  remove. That left out `emit_val`, which writes an expansion's result into
  the expander's buffer, and which the change removes too. The head saved
  1,068 instructions a turn on the 5-digit rows, where the band allowed at
  most 950.

Both bands rested on a hand choice of which work the change removes. Three
proposals, for a later decision:
- **Bands from the removed calls' inclusive cost.** From a call-stack
  profile, take every call the change deletes, with everything below it,
  less what the new path still calls. Then no set of functions is picked by
  hand.
- **One-sided claims where the method can only undercount:** the head saves
  at least a stated amount, with the controls as the measure of noise, as
  above.
- **Plants that test their never-true condition first,** so that a plant
  costs only a constant and its band comes from its own size. A plant whose
  condition still runs the change's checks costs what those checks cost. In
  the assignment-value bypass that was a second scan of the expression,
  about 10 instructions a byte.
