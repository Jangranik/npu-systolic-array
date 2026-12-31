import numpy as np
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer


async def tick(dut, n=1):
    for _ in range(n):
        await RisingEdge(dut.clk)
        await Timer(1, unit='ns')

async def setup(dut):
    dut.sum_out.value = 0
    dut.compute.value = 0
    dut.compute_count.value = 0 
    dut.reset.value = 1
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    await tick(dut)
    dut.reset.value = 0

def pack(values, width):
    word = 0
    for i, v in enumerate(values):
        word |= (int(v) & ((1 << width) - 1)) << (width * i)
    return word

def array_out(C, t):
    C = np.array(C)
    N = C.shape[0]
    c_skewed = [99] * N
    for j in range(N):
        if 0 <= t - N - j < N:
            c_skewed[j] = int(C[t-N-j][j])
    return pack(c_skewed, 32)

@cocotb.test()
async def test_collector(dut):
    await setup(dut)
    N = int(dut.N.value)
    rng = np.random.default_rng(0)
    C = rng.integers(-100000, 100000, size=(N, N))

    await tick(dut, 2)
    assert dut.done.value == 0, f"Done got set to 1 at start"

    for t in range(3 * N - 1):
        dut.sum_out.value = array_out(C, t)
        if t == 3 * N - 2:
            dut.compute.value = 0
            dut.compute_count.value = 0
        else:
            dut.compute.value = 1
            dut.compute_count.value = t  

        assert dut.done.value == 0, f"Done got set to 1 at t {t}"
        await RisingEdge(dut.clk)
        await Timer(1, unit='ns')

    assert int(dut.C.value) == pack(C.flatten(), 32), f"Failed C is {int(dut.C.value)}, while it actually was supposed to be {pack(C.flatten(), 32)}"
    assert dut.done.value == 1, "Done was never set to 1."

@cocotb.test()
async def test_back_to_back(dut):
    await setup(dut)
    N = int(dut.N.value)
    rng = np.random.default_rng(0)
    C = rng.integers(-100000, 100000, size=(N, N))

    for t in range(3 * N - 1):
        dut.sum_out.value = array_out(C, t)
        if t == 3 * N - 2:
            dut.compute.value = 1
            dut.compute_count.value = 0
        else:
            dut.compute.value = 1
            dut.compute_count.value = t  

        assert dut.done.value == 0, f"Done got set to 1 at t {t}"
        await RisingEdge(dut.clk)
        await Timer(1, unit='ns')

    assert int(dut.C.value) == pack(C.flatten(), 32), f"Failed C is {int(dut.C.value)}, while it actually was supposed to be {pack(C.flatten(), 32)}"
    assert dut.done.value == 1, "Done was never set to 1."
    dut.compute_count.value = 1
    await tick(dut)
    assert dut.done.value == 0, "Done is not 0"

    

        

