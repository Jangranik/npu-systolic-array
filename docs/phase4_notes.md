# Phase 4: synthesis
 
Three versions of the design, built by Vivado for the chip on my board: how much of the chip they use, how fast the clock can go, and what limits it.
 
## Result
 
At $N = 8$, with a new $A$ and $B$ for every multiply. Every clock in this table was met after routing.
 
| | Phase 3 | Double buffered | Double buffered + $A$ register |
|---|---|---|---|
| Ticks per multiply | 31 | 22 | 22 |
| Clock | 125 MHz (8 ns) | 125 MHz (8 ns) | 222 MHz (4.5 ns) |
| Slack | 0.132 ns | 0.237 ns | 0.184 ns |
| **Time per multiply** | **248 ns** | **176 ns** | **99 ns** |
| Speedup over phase 3 | | $1.41\times$ | $2.5\times$ |
 
- **Double buffering gives $1.41\times$.** It uses fewer ticks and doesn't slow the clock down.
- **The register after the $A$ memory gives another $1.78\times$.** It makes each tick shorter and keeps the 22 ticks.
- I didn't try the register on phase 3, which would probably get faster too. So $2.5\times$ is for both changes together, not for double buffering.
 
## Setup
 
- Chip: XC7Z020 in the CLG400 package. Part name in Vivado: `xc7z020clg400-1`.
- The speed grade isn't readable on the chip, so I used $-1$, the slowest one. A faster chip would still meet these timings.
- Vivado 2025.2, run with `fpga/synth.tcl`: synthesis, placement and routing.
- `top` is built on its own (out of context), because `C` is 2048 bits wide and the chip doesn't have that many pins.
- Phase 3 is the `phase3-baseline` tag, with `use_dsp` added to the PE for the DSP runs. All versions use the same script and settings.
 
$$\text{slowest path} = \text{period} - \text{slack} \qquad \text{MHz} = \frac{1000}{\text{period in ns}}$$
 
## Parts used
 
| | Chip has | Phase 3, LUTs | Double, LUTs | Phase 3, DSPs | Double, DSPs | Double + $A$ register, DSPs |
|---|---|---|---|---|---|---|
| DSPs | 220 | 0 | 0 | 64 | 64 | 64 |
| LUTs | 53200 | 5150 | 5151 | 126 | 137 | 116 |
| Registers | 106400 | 3864 | 4380 | 2919 | 3006 | 3063 |
 
"LUTs" and "DSPs" say what the multiply and add is built from. The two LUT versions also use 2 block RAMs, one for $A$ and one for $B$. The counts are from the 10 ns runs (LUTs), the 7 ns runs (DSPs) and the 5 ns run (with the $A$ register).
 
- **Cost of double buffering:** with LUTs, 516 more registers (13%) and 1 more LUT. 512 of the registers are `w_next`: 8 bits in each of 64 PEs. With DSPs it costs only 87 more, probably because the DSPs have registers inside them that Vivado can use.
- **Cost of the $A$ register:** 57 more registers.
 
## All timing runs
 
Slack in ns. Negative means it was too slow for that clock.
 
| Period | Phase 3, LUTs | Double, LUTs | Phase 3, DSPs | Double, DSPs | Double + $A$ register, DSPs |
|---|---|---|---|---|---|
| 10 ns | 0.894 | 0.995 | | | |
| 9 ns | 0.463 | 0.250 | | | |
| 8 ns | -0.063 | 0.108 | 0.132 | 0.237 | |
| 7 ns | -0.908 | -1.049 | -1.282 | -0.624 | 0.911 |
| 6 ns | | | -1.615 | -1.629 | 0.657 |
| 5 ns | | | -2.611 | -2.623 | 0.149 |
| 4.5 ns | | | | | 0.184 |
| 4.4 ns | | | | | -0.020 |
| 4 ns | | | | | -0.285 |
| **Shortest slowest path** | 7.908 | 7.892 | 7.611 | 7.623 | 4.285 |
 
With LUTs, the faster version switches at every period. The differences are placement luck, not a real advantage for either one.
 
## What limits the clock
 
| Version | Slowest path | Why |
|---|---|---|
| LUTs | `w` to `psum`, inside one PE | The multiply and the 32-bit add both have to finish in one tick. The next slowest paths do the same work in other PEs, so there isn't one bad spot |
| DSPs | $A$ memory to the DSP of PE row 0, column 0 | Row 0 had no register in the skew, so the memory read and the multiply shared one tick |
| DSPs + $A$ register | $A$ memory to the input register of the same DSP | Only the memory read, one LUT and the wire are left. The multiply has its own tick |
 
Double buffering doesn't touch the first two paths, so it doesn't change the clock.
 
## The $A$ register
 
Every row of the skew gets one more register: row $k$ goes through $k + 1$ instead of $k$. It has to be all 8 rows, because the skew only works if each row arrives one tick after the row above it.
 
$A$ now reaches the array one tick later, so `top.sv` delays the control signals to match:
 
| Signal | Goes to | Delayed? | Why |
|---|---|---|---|
| `compute` | Array, collector | Yes | It has to line up with $A$ |
| `compute_count` | Collector | Yes | The results come out one tick later |
| `swap` | Array | Yes | The last PE still needs its old weight on the delayed last tick |
| `load` | Array | No | $B$ doesn't go through the skew |
| All of them | Address | No | It fetches $A$, so delaying it would make $A$ late again |
 
The controller, address, collector and PE files didn't change. It still takes 22 ticks per multiply, and only the first result comes one tick later. All 24 tests pass at $N = 8$, and the top tests pass at $N = 2$, 4 and 8.
 
| Break | Result |
|---|---|
| `swap` not delayed | Top `test_back_to_back` fails on the first job, because $B_2$ replaces $B_1$ one tick early. `test_top` still passes, because nothing is computing when it swaps |
| Skew depth $k$, with the loop starting at row 0 | `test_skew` stops on the first tick: row 0 is `x`. A depth of 0 makes an array `[0:-1]`, which has two slots in Verilog, and the output reads the one that's never written |
 
## Predictions
 
| Prediction | Result |
|---|---|
| 64 DSPs, the same in both versions | 0 at first: Vivado built the 8-bit multipliers from LUTs. 64 after adding `use_dsp` |
| 512 extra registers for double buffering | 516 |
| The clock first fails at 8 ns (LUTs) | Right for phase 3. Double buffering just met it, with 0.108 ns left |
| With DSPs, fewer LUTs and a shorter slowest path | Right: 97% fewer LUTs, but the path is only 3% shorter |
| About 6 ns with the $A$ register | Better than that: it meets 4.5 ns |
 
## Decision
 
| Choice | Picked | Alternative | Why |
|---|---|---|---|
| Multiply and add | DSPs, with `(* use_dsp = "yes" *)` on the PE | LUTs, Vivado's own choice | 97% fewer LUTs and a slightly faster clock. The array uses 64 of the chip's 220 DSPs |