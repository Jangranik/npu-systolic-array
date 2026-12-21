##Output Stationary Design

- Each PE owns one $c_{ij}$, which is accumulated in place.
- Rows of A and the Columns of B enter skewed, one edge per row or column.
- An 8 x 8 multiply with K = 8 finishes at edge 22.
- The skew is build with shift registers, 56 stages total and about 450 flip-flops.

##Weight Stationary Design
- Each PE stores one value of B and keeps it, only A has to stream through.
- The partial sum is calculated down each column and the finished $c_{ij}$ is at the bottom.
- But we do have to consider that then each column will have to carry 32 bits instead of 8 bits.
- Also the weights will have to be loaded before anything can even happen so we will need extra shift registers. 
- This design is better as when we run a real neural network through it, it will be able to reuse weights.

**The final choice is weight stationary, so that we can run a real neural network through it.**

| Name | Direction | Width | Signed? |  
|---|---|---|---|
| b_in | Top in | 8 bits | Signed |
| a_in | Left in | 8 bits | Signed | 
| sum_in | top in | 32 bits | Signed | 
| b_out | bottom out | 8 bits | Signed |
| a_out | right out | 8 bits | Signed | 
| sum_out | bottom out | 32 bits | Signed | 
| clk | In | 1 bit | unsigned | 
| mode_cl | In | 1 bit | unsigned (1 is compute, 0 is load) |
| reset | in | 1 bit | unsigned (1 is reset) |

| Register | Load mode (mode_cl = 0) | Compute mode (mode_cl = 1) |
| weight | <= b_in | holds |
| a | holds | <= a_in |
| partial sum | holds | <= sum_in + a_in × weight |
| all | cleared on reset (synchronous) | cleared on reset (synchronous) |

## PE test plan

| # | Case | Expected | Catches |
|---|---|---|---|
| 1 | Negative `a` × positive weight (e.g. -2 × 3) | The exact value (-6) | Inputs treated as unsigned; broken sign extension |
| 2 | Load weight 5; switch to compute with `b_in` = 0, `a_in` = 2, `sum_in` = 0 | `sum_out` = 10, weight still 5 | `mode_cl` polarity flipped |
| 3 | Change `a_in` between edges (and `b_in` in load mode) | `a_out` keeps its old value until the edge, then equals `a_in` | Missing output register; updating on the wrong edge |
| 4 | Fill all registers with nonzero values, raise `reset` between edges | Outputs unchanged before the edge, all 0 after | Reset that misses a register; asynchronous reset |
| 5 | Random `a`, weight (full int8) and `sum_in` (about $`\pm 2^{30}`$), many times | `sum_in + a × w` computed with plain Python ints | Bugs nobody predicted |
| 6 | Put known values in the `a` and partial-sum registers, switch to load mode, drive different values on `a_in` and `sum_in` for a few edges | `a_out` and `sum_out` keep the old values | `a` or partial sum not holding in load mode |

## PE test results

All six tests pass. Each was also run against a deliberately broken PE to confirm it can fail.

| # | Test | Bug introduced | Result |
|---|---|---|---|
| 1 | Negative × positive (-2 × 3 = -6) | Removed `signed` from `a_in` | Failed: got 762 (-2 read as 254) |
| 2 | Flipped mode polarity | Swapped load/compute in `pe.sv` | Failed: got `sum_out` = 0 (weight overwritten) |
| 3 | `a_out` timing | Wired `a_out` straight to `a_in` | Failed: got 2 before the edge, expected 0 |
| 4 | Synchronous reset | Made reset asynchronous | Failed: `a_out` cleared to 0 before the edge |
| 5 | 1000 random cases (seed 0) | Shrank `psum` to 16 bits | Tests 1–4 passed; failed at iteration 0 (got -7840) |
| 6 | `a` / partial sum hold in load mode | Let `a` update in both modes | Failed: got 3, expected 2 |

Lessons:
- Input values carry over between cocotb tests in one simulation, so `setup()` drives every input to 0 before reset.
- A "before the edge" check needs simulation time to pass (`await Timer`) after changing an input, or it can't see anything.