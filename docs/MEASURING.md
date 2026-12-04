# Measuring pelt's instruction counts

How a change that claims a speed effect is counted, and the rule that decides
which numbers judge it. A first rule was written after two count falsifiers
fired on moves the changes did not make (pelt#166, pelt#169); pelt#170 has the
history. The two changes measured under it showed that it left every headline
number unjudged, and that two-sided bands from a pilot miss. The rule below
replaces it; the last section says why.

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

1. **The count lines** are the instruction counts and call sites of the
   functions the change edits, on x86-64, and every row's count, all read
   from the same take's binaries. Every row's count is reported with controls
   A, D and E and the null control C beside it; the take carries all four.
2. **A row's noise limit** is the larger of three times the largest move any
   of controls A, D and E makes on that row in the same take, and 20
   instructions a turn.
3. **A speed claim is one-sided:** the head saves at least X instructions a
   turn on a row. It holds when the measured saving is at least X less the
   row's noise limit. The measured saving is always reported beside X.
4. **X comes from the removed work's inclusive cost,** in a call-stack
   profile of the row taken at trunk before the freeze (below). Where a full
   call-stack profile exists, a saving above that inclusive cost plus the
   noise limit is reported as unexplained: work the profile did not see.
5. **A flip does not void a row.** The take's shapes are reported beside the
   counts. A flip is a function on the row's path that calls a different set
   of functions out of line than it does in base, or calls one of them from a
   different number of call sites. A change in its size alone is not a flip.
6. **A plant tests its never-true condition first,** before any of the
   change's own checks, so that it costs only that test. Its move on every
   row must stay within the noise limit plus that test's cost, which the
   freeze states. A plant that removes the change's effect must miss the
   head's claims in the same take.

A claim that a row does not move, or grows by no more than a stated amount,
is judged against the same noise limit.

## The call-stack profile

X is computed from a profile of trunk's release binary, taken before the
freeze, beside exact counts of every row.
- **The probe.** Before anything is recorded, the take asks the host's perf
  for the hardware call stack (`perf record --call-graph lbr`: the last-branch
  records kept as a stack, which need neither frame pointers nor unwind
  tables). It is accepted only when the probe's record carries the call-stack
  mode in its own attributes and perf reports nothing else. If it is refused,
  the take falls back to the call-filtered branch stack (`-j any_call,u`, the
  last 32 calls), and then to plain samples.
- **The charge.** Each sample is charged by its stack to the innermost of the
  functions the change removes or keeps. The removed work's inclusive cost
  is everything below the calls the change deletes, less what the new path
  still calls. No set of functions is picked by hand.
- **The frame check.** A stack's frames are checked in pairs. Each call's
  target must be the start of the function holding the frame below, or the
  start of a function that jumps there without a call (a tail jump, read from
  the disassembly). A sample with a pair that fails below the function that
  decides its charge is unchecked, and its share of the removed cost is
  subtracted.
- **X** is the removed cost, less the unchecked share, less three standard
  errors, less a stated allowance for the new path's own new work.
- **Without the call stack,** the branch stack gives a lower bound, which
  still serves a one-sided claim; the unexplained-saving line is then not
  reported.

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

Under the first rule, a flip in `fast_shadow` voided the arithmetic rows, so
none of the change's moves on them was judged. Yet the controls moved the arithmetic rows by
2 instructions a turn. The plant carries the evaluator's flips without the
bypass, and moved them by −9 to +23. The change moved them by −931 to
−3,876. The plant was judged instead by the second witness: the expander's
share of the profile samples, times the row's count.

## Why the rule changed

**Flips are the norm.** The first rule voided a row on any flip on its path.
Flips on a row's path are the usual case, not the exception:
- on x86-64, every control build in both readings flipped `fast_shadow`, six
  of six;
- on macOS arm64, the three controls of the second reading did the same.

So that rule left the headline number of every speed change reported and
never judged. Most flips are small: in the second reading the controls moved
the arithmetic rows by 2. The one large flip seen so far, `xw` in the first
reading, moved them by up to 325. With the noise limit, the long arithmetic
row in the second reading needed a move larger than 20. Had a control
flipped `xw` as D did in the first reading, it would have needed more than
975. The limit must also cover jitter the controls miss: in the first
reading, a change that reached no row moved them by up to 31, outside all
three controls' span.

**Predicted bands missed twice.** The bands a change froze came from a pilot
reading at trunk. In the two changes measured under the first rule, they
missed on the favourable side:
- **The arithmetic bypass** froze its per-call term from the expander
  helpers' static sizes, at 150 to 400 instructions a call. About 700 was
  measured.
- **The assignment-value bypass** froze its bands from the work its pilot
  charged, by call chain, to the functions it judged the change would
  remove. That left out `emit_val`, which writes an expansion's result into
  the expander's buffer, and which the change removes too. The head saved
  1,068 instructions a turn on the 5-digit rows, where the band allowed at
  most 950.

Both bands rested on a hand choice of which work the change removes. The
inclusive cost from a call stack removes that choice. A one-sided claim
cannot miss on the favourable side, and the reported saving keeps a larger
gain in view.

**The plants.** The assignment-value bypass's plant B cost what its condition
cost: it scanned the expression before falling through to the old route,
which scanned it again, about 10 instructions a byte. With its never-true
test first, it would have cost only that test.

Applied to those two changes, with each frozen band's lower edge as X and the
controls' moves as the noise limits, this rule would have judged every row
of both, and every claim on the head would have held. The assignment-value
bypass's plant B moved the claimed rows by +56 to +224, past the noise limit
of 20. That is the cost of its condition's scan, which the never-true test
first removes.

## What a plant and the controls cannot bound

Two limits showed in the count takes of a route for assignment-only commands that runs without the fast path's shadow state (Linux x86-64, 2026-11-29). The route was not merged; its heads and plants stay on the remote by sha.

**A plant nulls only what sits behind its condition.** A never-true plant switches off what its condition guards, and nothing else. When a change's cost includes a new call into a hot part of the program, the plant still carries that call site, and the compiler's whole-module inliner reshapes the callee for every caller.
- In the route's second take (head 4af86ef), the arithmetic evaluator's source was byte for byte the base's. Its plant B (0e8f92d) never took the route. Yet in plant B's binary the evaluator was re-made:
  - its whitespace helper ran out of line in four functions;
  - the word expander grew from 567 to 747 instructions.
- Plant B then moved the arithmetic rows by +58 to +329 instructions a turn, growing with the expression's length.
- The first version of the change also edited the evaluator, and its plant B (c484a44) did the same.

Such a change needs its shared cost measured from a pilot that builds it, and claimed as a line of its own. A plant line cannot hold it.

**The layout controls bound an uncalled function's noise, not a new caller's.** Controls A, D and E add a function nothing calls. Across both takes they moved every row by at most 4 instructions a turn, and never re-made the evaluator. A change that adds a caller to a hot function can reshape that function and its callees in a way no uncalled function does. The controls remain the measure of jitter; a change of that kind must predict its own re-made cost.


## Exact native history baseline after the liveness fix

The read-shadow preprocessing helper returns before recursive function dispatch,
so its by-value shell snapshot is no longer held by `run_slow`. On macOS arm64
with wolf 0.2.44, the measured `run_slow` frame falls from 9280 to 5904 bytes.
The explicit foundation also prepares the once-per-shell warning scalar before
its history behavior is enabled; its padded byte layout does not grow.

The exact frozen native profile is `tests/limits/history-native-arm64.json`.
At an 8192-KiB stack, function depth rises 143 to 151, eval 76 to 81 and dot
117 to 123. The exact 65000-KiB function result rises 1156 to 1223. Parentheses
remain 7148 and else-chains 46875; arithmetic frames and normalized calls stay
unchanged. The guard compares exact values, not widened tolerances or minima.
These are measured native-arm64 values, not a release or other-host claim.
