# Phase 1: Reference Model

## Purpose
This model is a python function which computes the product of two int8 matrices as an int32. It is used to compare to the hardware and ensure that our hardware is working correctly. The model is a source of truth which we will compare to bit by bit.


## Number format decisions
**Q1: If A and B are int8 NumPy arrays, what dtype does A @ B return? What goes wrong?**
It does matrix multiplication, however its range is still from -128 to 127 so any time a number is greater than that it does modulo 256. It returns int8.

**Q2: For K = 8, what are the largest and most negative possible outputs? How many accumulator bits are needed, and why does (-128)(-128) add a bit?**
MAX: 131,072
MIN: -130,048

n=19, since when we multiply (-128)(-128), there is no int8 representation of 128 thats where the extra bit comes from.
The product of two n bit numbers is a number that is 2n-1 bits, and 2n in the case we do (-128)(-128), which gives us 16 bits. 
The sum of K products adds $\lceil \log_2 K \rceil$ bits. so then $2 \cdot 8 + \log_2 K = 19$

**Q3: Why use a 32-bit accumulator anyway?**
Because a 32 bit accumulator can handle K in the range 0 to to 65536, real neural networks use anywhere from 4000 to 16000 which is well inside our range. And we use 32 since there is already int32_t for us to use as our ARM Cortex A-9 is a 32 bit processor, so it will need to do only 1 read.

**Q4: Does rng.integers(-128, 127) cover the full int8 range?**
No, the 127 is not inclusive, so use rng.integers(-128, 128).

##Input Rule
Refuse any non-integer value, any value outside [-128, 127] and any K > 65,536. After the checks pass, convert all into int8.
K > 65,536 cannot happen as only 4 of the rows of A would fit before B gets space. And if the value is outside of [-128, 127] then it would be turned into its 2s complement giving us a wrong result.

## Test plan
**Q5: Which cases will you test, and what bug does each catch that the others don't?**
| Case | Expected | What it catches |
|---|---|---|
| All -128 times all -128 | +131,072 for K = 8 | Catches int8 wraparound(Output 0) and an accumulator 1 bit too narrow(-131072) |
| All -128 times all 127 | -130,048 for K = 8 | If treated unsigned gives +130,048 |
| If K, M, and N are all different values(such as 3x4 and 4x2 matrices), and each cell has to be a different value | the triple loop gives us the expected value | Computer A times transpose B, or if it computes the transpose of A times B|
| An asymmetric A times the identity matrix | A | If we mix up i and j |
| Times all 0s after a run with the -128 times -128 | Outputs all 0s | If the accumulator never cleared its output will output +131,072|
| Random matrices with M, K, and N ranging from 1 to 16, and values from -128 to 127 | Matches the triple loop checker | Mixed, signs, unusual sizes, and combinations of values |
| Input matrix A with 128 at the end of the matrix and B is the identity matrix | raises valueError | the input upper bound is off by 1 |
| Input matrix B with -129 at the end of the matrix and A is the identity matrix | raises valueError | the input lower bound is off by 1 |
| Input matrix A with floats at the end of the matrix and B is the identity matrix | raises valueError | the input accepts floats |
| Input matrix 1x65537 and 65537x1 | raises valueError | the K upper bound is off by 1 |
| Input matrix 1x65536 and 65536x1 | compare with triple loop | the K bound is 1 lower than it should be |

**Q6: Why check against a hand-written triple loop instead of trusting np.matmul?**
Integers in python cannot overflow that is why we use it as the test. We use it to check instead of np.matmul or else we would have the same mistakes in both and we would not catch them as they would just have the same values.

Deadline: December 18th
Done When: 
On HDLBits have completed every problem for these sections:
- hierarchy, procedures, generate, for loops
- Arithmetic Circuits(adders and signed overflow)
- Counters
- Latches and Flip-flops
- Shift Registers
- FSMs(Up to simple MOORE and MEALY machines)
- Writing test benches

Reference Model:
- 1000 random tests have to pass
- Check all other individual cases

- afterwards fill in the results
- compare with what we wrote in this document
- write notes and commit to github

## Results
- Did the tests pass? Which failed first, and why?
| Bug Introduced | Test that caught it | Result |
|---|---|---|
| .astype(np.int8) instead of int32 | test_wraparound_narrow | Failed: every entry $0$, dtype=int8 |
| Result returned transposed (.T) | test_random_cases | Failed at iteration 0 |
| Range check changed to > 128 | test_int_upper_limit | Failed: DID NOT RAISE |
| numB half of the dtype check deleted | test_int_upper_limit | Failed; test_float_A still passed |
| .astype(np.int16) instead of int32 | test_worst_k | Failed: $2^{30}$ overflowed |
| ndim check deleted | test_dimension1DA, test_dimension3DB | Failed: IndexError (1-D) and DID NOT RAISE (3-D) |
| Zero-dimension check deleted | test_0dimensionA, test_0dimensionB | Failed: a different ValueError message, so match failed |
| Mismatch check deleted | test_diffk | Failed: NumPy's own error, so match failed |
| None possible (the model keeps no state) | test_leftover_sum | Passes trivially; the test exists for the hardware |


- Did Python agree with your answers to Q1–Q4? If not, what was wrong in your reasoning?
- Q1: confirmed as int8 @ gave us all 0s with dtype=int8.
- Q2 and Q3: confirmed by test_wraparound_narrow and test_worst_k
- Q4: the fixed rng.integers(-128, 128) call in the generator.