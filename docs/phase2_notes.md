# Phase 2 rundown
 
## Design choices
 
| Choice | Picked | Alternative | Why |
|---|---|---|---|
| Dataflow | Weight-stationary | Output-stationary | Can run a real neural network layer; harder, so a better learning experience |
| Weight and partial-sum ports | Separate (8-bit and 32-bit) | One shared 32-bit port | Keeps double buffering possible later |
| `a_out`, `b_out` | Registered | Wired straight through | Each value moves one PE per edge |
| Load mode | `a` and partial sum hold | Keep updating | No $A$ data arrives while loading |
| Reset | Synchronous, clears every register | Asynchronous | Xilinx DSP slices only support synchronous reset; nothing starts unknown |
| Top `sum_in` | Kept as a port, fed 0 for now | Tied to 0 inside | Lets tiling feed in earlier partial results |
| Right `a_out`, bottom `b_out` | Not array ports | Brought out | With one array, the next tile comes from memory |
| Array size | Parameter `N`, default 8 | Fixed 8 | Can be tested at $N = 2$ first |
| Double buffering | After phase 3 | Now | Needs the controller to coordinate it |
 
Cost of weight-stationary: 32-bit links down each column, $N$ extra edges to load the weights, a load/compute mode in every PE, and one more controller state.
 
## Array timing
 
Edges are counted from 1. $i$, $j$, $k$, $t$ are counted from 0.
 
| What | Rule | $N = 2$ | $N = 8$ |
|---|---|---|---|
| Loading | Rows of $B$ go in last row first, one per edge | 2 edges | 8 edges |
| Input skew | On pass $t$, PE row $k$ gets $A[t-k][k]$, or 0 if that row doesn't exist | | |
| Output $c_{ij}$ | Bottom of column $j$ after compute edge $i + j + N$ | $c_{00}$ after 2 | $c_{00}$ after 8 |
| Row leaving column $j$ on pass $t$ | $i = t + 1 - N - j$ | | |
| Last output | After compute edge $3N - 2$ | 4 | 22 |
 
## Array tests
 
| Test | What it does | $N = 2$ | $N = 8$ |
|---|---|---|---|
| `test_load` | Loads $B$ and checks every PE's weight register | Pass | Pass |
| `test_multiply` | One known multiply compared with the phase 1 model | Pass | Pass (inputs padded with zeros) |
| `test_random` | 100 random int8 multiplies compared with the phase 1 model, no reset between them | Pass | Pass |
 
## Array break checks
 
| Break | $N$ | Result |
|---|---|---|
| Load columns of $B$ instead of rows | 2 | `test_load` fails: got $-3$, sent $-2$ |
| `b_in` wired to `b_w[1][i]` instead of `b_w[0][i]` | 2 | `test_load` crashes: top row of weights is `z` |
| `mode_cl` left at 0 during compute | 2 | `test_multiply` gets all zeros; `test_load` still passes |
| `sum_w` narrowed to 16 bits | 8 | Only `test_random` fails, at iteration 0 |
 
## Lessons
 
- Put in one break at a time. Two at once hid the first one's result.
- Run `make clean` after changing `N` in the Makefile, or the old build runs again.
- Inputs keep their values between tests, so `setup` drives every input.
- A small matrix on a big array has to be padded with zeros, because the timing follows the array size, not the matrix size.
 