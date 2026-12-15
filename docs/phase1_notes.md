# Phase 1: Reference Model

## Purpose
What the model computes, and why every RTL test depends on it. (2–3 sentences)

## Number format decisions
**Q1: If A and B are int8 NumPy arrays, what dtype does A @ B return? What goes wrong?**
It does matrix multiplication, however its range is still from -128 to 127 so any time a number is greater than that it does modulo 256.

**Q2: For K = 8, what are the largest and most negative possible outputs? How many accumulator bits are needed, and why does (-128)(-128) add a bit?**
131,072
-130,048

n=19, since when we multiply (-128)(-128), there is no int8 representation of 128 thats where the extra bit comes from.
The product of two n bit numbers is a number that is 2n-1 bits, and 2n in the case we do (-128)(-128), which gives us 16 bits. 
The sum of K products adds $\lceil \log_2 K \rceil$ bits.

**Q3: Why use a 32-bit accumulator anyway?**
Because a 32 bit accumulator can handle K in the range 0 to to 65536, real neural networks use anywhere from 4000 to 16000 which is well inside our range. And we use 32 since there is already int32_t for us to use as our ARM Cortex A-9 is a 32 bit processor, so it will need to do only 1 read.

**Q4: Does rng.integers(-128, 127) cover the full int8 range?**
No, the 127 is not inclusive.

## Test plan
**Q5: Which cases will you test, and what bug does each catch that the others don't?**
| Case | Expected | What it catches |
|---|---|---|
| All -128 times all -128 | +131,072 | Catches int8 wraparound and an accumulator 1 bit too narrow |
| All -128 times all 127 | -130,048 | If treated unsigned gives +130,048 |
| If the model computes $AB^T$ instead | - | Error if not an even matrix or a wrong value if even but different values in each cell |
| Times the identity matrix | A | If we mix up i and j |
| Times all 0s | Outputs all 0s | If the accumulator never cleared its output |
| Random matrices | - | Combinations of values, sign, sizes, etc. |

**Q6: Why check against a hand-written triple loop instead of trusting np.matmul?**
Integers in python cannot overflow that is why we have to test it with hand-written loops.

## Results (fill in after running)
- Did the tests pass? Which failed first, and why?
- Did Python agree with your answers to Q1–Q4? If not, what was wrong in your reasoning?