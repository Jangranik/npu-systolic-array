# Phase 3 rundown
 
## What the controller does
 
It does in hardware what the phase 2 cocotb test did in Python: load $B$ into the array, then feed in $A$ while the results come out. It is a state machine with a counter next to it.
 
## Ports
 
`rtl/controller.sv`, with parameter `N` (default 8). It only decides when things happen, so no matrix data passes through it.
 
| Port | Direction | Width | Meaning |
|---|---|---|---|
| `clk` | input | 1 | Clock |
| `reset` | input | 1 | Synchronous reset, goes to WAIT |
| `new_A` | input | 1 | A new $A$ is ready |
| `new_B` | input | 1 | A new $B$ is ready |
| `mode_cl` | output | 1 | To the array: 0 = load, 1 = compute. 0 only in LOAD |
| `clear_a` | output | 1 | $A$ was taken, so set `new_A` back to 0. 1 in COMPUTE |
| `clear_b` | output | 1 | $B$ was taken, so set `new_B` back to 0. 1 in LOAD |
| `count` | output | `$clog2(3N-2)` | Which edge of LOAD or COMPUTE this is. The address module and the collector read it |
 
## States
 
| State | `mode_cl` | What happens |
|---|---|---|
| WAIT | 1 | Nothing is running. The weights stay in the array. |
| LOAD | 0 | $B$ shifts in, one row per edge, for $N$ edges |
| COMPUTE | 1 | $A$ goes in skewed and results come out, for $3N - 2$ edges |
 
`count` starts from 0 on the first edge of LOAD and of COMPUTE, so the last edge is the number of edges minus 1.
 
## Transitions
 
| From | Condition | To |
|---|---|---|
| reset | | WAIT |
| WAIT | No new $B$, no new $A$ | WAIT |
| WAIT | New $B$ (with or without a new $A$) | LOAD |
| WAIT | New $A$, no new $B$ | COMPUTE |
| LOAD | `count` $= N - 1$, new $A$ is there | COMPUTE |
| LOAD | `count` $= N - 1$, no new $A$ | WAIT |
| COMPUTE | `count` $= 3N - 3$ | WAIT |
 
Otherwise LOAD and COMPUTE stay where they are.
 
```mermaid
stateDiagram-v2
    [*] --> WAIT: reset
    WAIT --> LOAD: new B
    WAIT --> COMPUTE: new A, no new B
    LOAD --> COMPUTE: count = N-1, new A
    LOAD --> WAIT: count = N-1, no new A
    COMPUTE --> WAIT: count = 3N-3
```
 
## Design choices
 
| Choice | Picked | Alternative | Why |
|---|---|---|---|
| `mode_cl` in WAIT | 1 | 0 | With 0, every edge loads whatever is on `b_in` and the weights are lost |
| Reusing weights | New $A$ alone goes straight to COMPUTE | Always reload $B$ | The weights are still in the array after a multiply, so one $B$ can serve many $A$ |
| $B$ ready, $A$ not | Load $B$ right away | Wait for both | $A$ then needs 22 edges instead of $8 + 22 = 30$ at $N = 8$, if $B$ came at least 8 edges earlier |
| Waiting for $A$ after an early load | Go back to WAIT | Add a new state | WAIT already holds the weights and leaves when $A$ arrives |
| Telling the controller what is ready | Two separate inputs, new $B$ and new $A$ | One 2-bit input | Same hardware, and the names make the code easier to read |
| Clearing new $B$ and new $A$ | Handshake | Leave them at 1 | See below |
 
## Handshake
 
If new $B$ stays at 1 with no $A$, the controller repeats LOAD, WAIT, LOAD, WAIT and keeps reloading the same $B$. If new $A$ stays at 1, it repeats COMPUTE, WAIT and redoes the same multiply.
 
A module can't change its own inputs, so the controller has two outputs that tell the outside when to clear them:
 
| Output | 1 in | Meaning |
|---|---|---|
| `clear_b` | LOAD | $B$ was taken, so the outside sets `new_B` back to 0 |
| `clear_a` | COMPUTE | $A$ was taken, so the outside sets `new_A` back to 0 |
 
## Controller tests
 
All four pass at $N = 2$ and $N = 8$. Ticks count clock edges after the inputs are set, and `tick` 0 is still WAIT.
 
| Test | What it does |
|---|---|
| `test_mode` | New $A$ and new $B$ together. Checks `mode_cl` in WAIT, on both sides of the end of LOAD, and `clear_a` on both sides of the end of COMPUTE, so both lengths are exact |
| `test_clearb` | New $B$ alone. The test clears `new_B` when `clear_b` goes to 1, then checks that the controller returns to WAIT and stays there |
| `test_cleara` | New $A$ alone, the weight reuse path. Same check with `new_A` and `clear_a` |
| `test_reset` | Raises `reset` in the middle of LOAD and checks for WAIT one edge later |
 
## Controller break checks
 
At $N = 8$, one break at a time.
 
| Break | Result |
|---|---|
| `mode_cl` inverted | `test_mode` fails in WAIT: `mode_cl` is 0, expected 1 |
| LOAD one edge short | `test_mode` fails at tick 8: `mode_cl` is 1, expected 0, because it is already in COMPUTE |
| COMPUTE one edge short | `test_mode` fails at tick 30: `clear_a` is 0, expected 1 |
| `new_B` never cleared | `test_clearb` fails on its last check: `mode_cl` is 0, because it is loading again |
| `new_A` never cleared | `test_cleara` fails on its last check: `clear_a` is 1, because it is computing again |
| Reset removed | `test_reset` fails: `clear_b` is 1, because it is still in LOAD. The other three tests still pass |
 
## Memory
 
One generic memory module with `WIDTH` and `DEPTH` parameters, used once per matrix. A read gives one word per edge, so a word has to hold everything the array takes in on one edge.
 
| Matrix | One word holds | Width | Depth | Address bits | At $N = 8$ |
|---|---|---|---|---|---|
| $B$ | One row | $8N$ | $N$ | `$clog2(N)` | 8 words of 64 bits, 3 address bits |
| $A$ | One row | $8N$ | $N$ | `$clog2(N)` | 8 words of 64 bits, 3 address bits |
 
- Value $k$ of an $A$ word goes to PE row $k$. A row of $A$ enters the left side standing up, so $A$ looks transposed next to the array, but nothing has to transpose it.
- The skew is added after the read, in its own module.
- Memory, addresses, skew and the result collector each get their own file in `rtl/` and their own tests.
 
### Memory ports
 
`rtl/memory.sv`. No reset, because BRAM can't clear its contents and every new matrix overwrites the old one.
 
| Port | Direction | Width | Meaning |
|---|---|---|---|
| `clk` | input | 1 | Clock |
| `we` | input | 1 | Write enable: store `wdata` on this edge |
| `waddr` | input | `$clog2(DEPTH)` | Where to write |
| `wdata` | input | `WIDTH` | What to write |
| `raddr` | input | `$clog2(DEPTH)` | Where to read, on every edge |
| `rdata` | output | `WIDTH` | The word at `raddr`, one edge later |
 
### Memory tests
 
All three pass at 64 bits by 8 words.
 
| Test | What it does |
|---|---|
| `test_write_enable` | Writes 127 and reads it back, then changes `wdata` with `we` at 0 and checks that 127 is still there |
| `test_addr` | Writes a different value to every address first, then reads them all back |
| `test_read_delay` | Overwrites 55 with 100 while reading the same address, and checks that `rdata` is still 55 on that edge |
 
### Memory break checks
 
| Break | Result |
|---|---|
| `if (!we)` | `test_write_enable` stops with a ValueError: nothing was written, so `rdata` is `x` |
| `if (we)` deleted | `test_write_enable` fails on its last check: $-128$, expected 127 |
| Every address uses slot 0 | `test_addr` fails at address 0: it holds the last value written, $-124$ |
| Unclocked read (`assign`) | Only `test_read_delay` fails: 100, expected 55 |
 
## Read addresses
 
`rtl/address.sv`, no clock. A BRAM read arrives one tick after its address, so every address asks for the row needed on the **next** tick.
 
| State | `addr_b` | `addr_a` | `real_row` |
|---|---|---|---|
| WAIT | $N - 1$ | 0 | 0 |
| LOAD | $N - 2 -$ `count` | 0 | 0 |
| COMPUTE | don't care (0) | `count` $+ 1$ | 1 while `count` $< N$ |
 
- $B$ goes in last row first, so row $N - 1$ is asked for in WAIT, before LOAD starts.
- When `real_row` is 0, `top` sends zeros into the skew instead of the memory's row. The rows never mix, so repeated rows wouldn't change $C$, but zeros give cleaner waveforms.
 
`test_address` drives `clear_a`, `clear_b` and `count` like the controller would, and checks all three outputs in every state.
 
| Break | Result |
|---|---|
| `real_row` always 1 in COMPUTE | Fails at `count` $= 8$ |
 
## Skew
 
`rtl/skew.sv`. Value $k$ of a row comes out $k$ ticks late. Path 0 is a plain wire. Paths 1 to $N - 1$ are one `shift_reg` each, 8 bits wide and $k$ registers deep, made with a `generate` loop. There is one `skew` in `top`, and it gets one row per tick.
 
`test_skew` sends in a random $A$, then zeros, and compares every tick of COMPUTE ($3N - 2$) with the Python `skew(A, t)`.
 
| Break | Result (at $N = 8$) |
|---|---|
| Depth $k + 1$ | Fails on tick 1: path 1 shows 0, expected 35. The value is one tick late |
| `s[i] <= s[i]` | Fails on tick 2: path 2 shows 0, expected 2. Only paths 0 and 1 still work |
 
## Collector
 
`rtl/collector.sv`. The array already does the adding. The collector catches each finished value on the one tick it is at the bottom of its column and stores it in registers, not BRAM, because several values can arrive on the same tick.
 
| Value | When it is on `sum_out` |
|---|---|
| $c_{ij}$ | `count` $= N + i + j$, on column $j$ |
| $c_{N-1,\,N-1}$ | One tick after COMPUTE ends: WAIT, `count` $= 0$ |
 
- The last value looks the same as an idle tick, so `state_sw` remembers last tick's `clear_a`. `state_sw & ~clear_a` is true only on that tick.
- `done` goes to 1 when the last value is stored, and back to 0 on the first edge of the next COMPUTE.
- $c_{ij}$ is stored at `C[32*(N*i + j) +: 32]`, row 0 first.
 
`test_collector` plays the array: it puts a made-up $C$ on `sum_out` at the right ticks, with 99 wherever nothing real is due. It passes at $N = 2$, 4 and 8.
 
| Break | Result |
|---|---|
| `~clear_a` without `state_sw` | Fails before the first multiply: `done` is 1 after idle ticks |
| `done` one tick early | Fails at $t = 22$ ($N = 8$) |
| Store at `count` $= N + i + j + 1$ | Fails: wrong $C$ |
 
## Top
 
`rtl/top.sv` only has instances, wires and the `real_row` switch.
 
- $A$: memory, `real_row` switch, skew, array, collector.
- $B$: memory, array.
 
`test_top` uses only the outside ports: write both matrices, raise `new_A` and `new_B`, lower each one when its `clear` goes to 1, wait for `done`, compare with `ref_matrix_mul`. It passes 100 random multiplies in a row, with no reset in between, at $N = 2$, 4 and 8.
 
About half of the multiplies send only a new $A$ and reuse the $B$ already in the array. For those, the test skips four things: making a new $B$, `we_b`, `new_B`, and waiting for `clear_b`. The first multiply always sends a $B$.
 
| Break | Result |
|---|---|
| Test doesn't tick before waiting for `done` | Fails on the second multiply, because `done` is still 1 from the first |
| `mode_cl` $= 0$ in WAIT | Fails on the first multiply that reuses $B$: WAIT overwrote the weights and no LOAD follows to fix them. The version of the test without reuse still passed |
 
 
## Still to do
 
- Double buffering
 