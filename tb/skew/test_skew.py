import numpy as np
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer

async def setup(dut):
    dut.a.value = 0
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())  
    dut.reset.value = 1
    await RisingEdge(dut.clk)                                 
    dut.reset.value = 0
    rng = np.random.default_rng(0)

def skew(A, t):
    A = np.array(A)
    skewed = [0] * A.shape[0]
    for k in range(A.shape[0]):
        if 0 <= t-k < A.shape[0]:
            skewed[k] = int(A[t-k][k])
    print(skewed)
    return skewed

def pack(values, width):
    word = 0
    for i, v in enumerate(values):
        word |= (int(v) & ((1 << width) - 1)) << (width * i)
    return word

def unpack(word, width, n):
    out = []
    for k in range(n):
        v = (word >> (width * k)) & ((1 << width) - 1)
        if v >> (width - 1):        
            v -= 1 << width
        out.append(v)
    return out

@cocotb.test()
async def test_skew(dut):
    rng = np.random.default_rng(0)
    await setup(dut)
    N = int(dut.N.value)
    A = rng.integers(-128, 128, size=(N, N))
    print(A)
    for k in range(3 * N - 2):
        if k < N:
            dut.a.value = pack(A[k], 8)
        else:
            dut.a.value = pack([0] * N, 8)
        await Timer(1, unit='ns')
        skewed = pack(skew(A, k - 1), 8)
        print(unpack(int(dut.skewed_a.value), 8, N))
        assert int(dut.skewed_a.value) == skewed, f"Skew: {unpack(int(dut.skewed_a.value), 8, N)}, Reference: {unpack(int(skewed), 8, N)}"
        await RisingEdge(dut.clk)
        
