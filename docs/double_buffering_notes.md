# Double buffering
 
## What it does
 
In phase 3 the array sat still while each new $B$ loaded. Now the next $B$ loads during the current multiply, so the next multiply can start right away.
 
[phase3_notes.md](phase3_notes.md) describes the version without double buffering, with `mode_cl` and one `count`. This file only covers what changed.
 
## Result
 
Ticks per multiply, with a new $A$ and a new $B$ every time and the next job always waiting:
 
| | Formula | $N = 2$ | $N = 4$ | $N = 8$ |
|---|---|---|---|---|
| Phase 3 | $1 + N + (3N - 2) = 4N - 1$ | 7 | 15 | 31 |
| Double buffered | $3N - 2$ | 4 | 10 | 22 |
 
At $N = 8$ that is $31 / 22 \approx 1.41$ times as many multiplies in the same number of ticks. The clock speed of both versions is compared in phase 4.
 
- The 31 and all three double buffered numbers were measured in simulation. The phase 3 numbers at $N = 2$ and 4 come from the formula.
- The first result takes longer, because its $B$ has nothing to load behind.
- When a multiply reuses $B$, there is no load to hide, so only the WAIT tick is saved.
 
## PE
 
Each PE has two weight registers: `w` is used by the multiply, and `w_next` holds the next weight.
 
| Signal | When it is 1 |
|---|---|
| `load` | `w_next <= b_in`. `b_out` shows `w_next`, so $B$ still shifts down the column |
| `compute` | `sum_out` and `a_out` update. The multiply uses `w` |
| `swap` | `w <= w_next` |
 
The three are separate `if` statements, because they can happen on the same tick.
 
## Design choices
 
| Choice | Picked | Alternative | Why |
|---|---|---|---|
| Control signals | `load`, `compute`, `swap` | One `mode_cl` | Loading and computing can now happen at the same time |
| When to swap | On the last tick of COMPUTE, count $3N - 3$ | Earlier | The last PE still needs its old weight on that tick. `<=` lets the multiply use the old `w` on the same edge that replaces it |
| How to swap | One `swap` for the whole array | One per PE | Only one wire, and the last tick is safe for every PE |
| Controller | Two state machines, two counts | One | Loading and computing run at the same time and have different lengths |
| $B$ loaded, but the array is busy | HOLD state | Go back to waiting | Otherwise a third $B$ could load on top of the one still waiting to be swapped in |
| `clear_a`, `clear_b` | 1 for one tick, at count $N - 1$ | 1 for the whole state | The last row has been read by then, so the outside can write the next matrix |
 
A weight needs two ticks to be used: one to load, then one to swap. Both on the same edge would move the **old** `w_next` into `w`.
 
## Controller
 
| Load side | Leaves when | Goes to |
|---|---|---|
| LOAD_WAIT | New $B$ | LOAD |
| LOAD | `load_count` $= N - 1$ | HOLD |
| HOLD | `swap` | LOAD_WAIT |
 
| Compute side | Leaves when | Goes to |
|---|---|---|
| COMPUTE_WAIT | `start` | COMPUTE |
| COMPUTE | `compute_count` $= 3N - 3$, and `start` | COMPUTE again, count back to 0 |
| COMPUTE | `compute_count` $= 3N - 3$, no `start` | COMPUTE_WAIT |
 
- `start`: new $A$, and either the next $B$ is in HOLD, or no $B$ is loading or waiting (reuse).
- `swap`: the next $B$ is in HOLD, `start` is 1, and the array is idle or on its last tick.
 
## Changes in the other modules
 
| Module | Change |
|---|---|
| `address.sv` | Uses both counts, in two separate `if`/`else` pairs. `addr_a` is 0 on the last tick of COMPUTE, so row 0 is ready if the next multiply starts right away |
| `collector.sv` | `last_tick` remembers that the count was $3N - 3$. It is checked before `compute`, because the last value now arrives while the next multiply is already running |
| `top.sv` | New wires only |
| `memory.sv`, `skew.sv` | None |
 
With jobs back to back, `done` is 1 for only one tick, and `C` starts to change again $N$ ticks later. Whatever reads `C` has to take it before that.
 
## Tests
 
All 24 tests in the repo pass at $N = 8$. The new or rewritten ones:
 
| Test | What it does |
|---|---|
| PE `test_double_buffer` | Loads a second weight during a compute, and checks that the old one is used until `swap` |
| Array `test_double_buffer` | Computes $A_1 B_1$ while $B_2$ loads, then $A_2 B_2$ with no load in between |
| `test_address`, extra case | Load and compute at the same time, with the two counts one apart |
| Collector `test_back_to_back` | The last value of $C$ arrives while the next multiply is already running |
| Controller `test_mode` | New $A$ and $B$ together. Checks `load`, `swap` and `compute` on every tick |
| Controller `test_clearb` | New $B$ alone. It stays in HOLD, ignores another $B$, and swaps once $A$ arrives |
| Controller `test_cleara` | New $A$ alone (reuse). Never loads or swaps, and computes only once |
| Controller `test_reset` | Resets when `load_count` is $N - 2$, and checks that all five outputs are 0 |
| Top `test_back_to_back` | 20 jobs, with $A$ and $B$ sent by two functions running at the same time |
 
Controller timing, with tick 0 right after the inputs go up:
 
| Signal | New $A$ and $B$ | New $A$ only |
|---|---|---|
| `load` | 1 to $N$ | never |
| `swap` | $N + 1$ | never |
| `compute` | $N + 2$ to $4N - 1$ | 1 to $3N - 2$ |
| `clear_a` | | $N$ |
 
## Break checks
 
At $N = 8$, one break at a time.
 
| Break | Result |
|---|---|
| PE: `b_out` shows `w` | Only `test_double_buffer` fails: 5, expected 3 |
| PE: multiply uses `w_next` | Only `test_double_buffer` fails: 6, expected 10 |
| PE: `load` ignored during compute | PE test: 5, expected 3. Array test: fails on the second multiply, which is $A_2 B_1$ |
| `addr_a` without the 0 on the last tick | Top `test_back_to_back` fails at iteration 1: the first row of $A$ is wrong. `test_top` still passes |
| Phase 3 `done` check in the collector | Both `test_back_to_back` tests fail. `test_top` still passes |
| HOLD doesn't wait for `swap` | `test_clearb` and top `test_back_to_back` fail. `test_top` still passes |
| COMPUTE always returns to COMPUTE_WAIT | Only top `test_back_to_back` fails. All four controller tests still pass |
| LOAD one tick short | `test_mode` fails at $t = 8$ on `load` |
| COMPUTE one tick short | `test_mode` fails at $t = 31$ on `compute` |
| Reuse half of `start` removed | Only `test_cleara` fails, at $t = 1$: `compute` never starts |
| Counts not cleared by `reset` | Only `test_reset` fails: `clear_b` is 1 for a load that never finished |