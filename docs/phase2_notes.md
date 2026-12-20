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