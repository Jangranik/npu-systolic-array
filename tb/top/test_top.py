import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "model"))
from ref_model import ref_matrix_mul
import numpy as np
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer


async def tick(dut, n=1):
    for _ in range(n):
        await RisingEdge(dut.clk)
        await Timer(1, unit='ns')

async def setup(dut):
    dut.we_a.value = 0
    dut.we_b.value = 0
    dut.new_A.value = 0
    dut.new_B.value = 0
    dut.waddr_a.value = 0
    dut.wdata_a.value = 0
    dut.waddr_b.value = 0
    dut.wdata_b.value = 0
    dut.reset.value = 1
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    await tick(dut)
    dut.reset.value = 0

def pack(values, width):
    word = 0
    for i, v in enumerate(values):
        word |= (int(v) & ((1 << width) - 1)) << (width * i)
    return word

@cocotb.test(timeout_time=1, timeout_unit='ms')
async def test_top(dut):
    await setup(dut)
    N = int(dut.N.value)
    rng = np.random.default_rng(0)
    for i in range(100):
        new_b = rng.random() < 0.5 if i != 0 else 1
        A = rng.integers(-128, 128, size=(N, N))

        if new_b:
            B = rng.integers(-128, 128, size=(N, N))

        dut.we_a.value = 1
        if new_b:
            dut.we_b.value = 1
        for m in range(N):
            dut.waddr_a.value = m
            dut.wdata_a.value = pack(A[m].flatten(), 8)
            dut.waddr_b.value = m
            dut.wdata_b.value = pack(B[m].flatten(), 8)
            await tick(dut)
        dut.we_a.value = 0
        dut.we_b.value = 0

        dut.new_A.value = 1
        dut.new_B.value = new_b

        if new_b:
            while int(dut.clear_b.value) == 0:
                await tick(dut)
            dut.new_B.value = 0

        while int(dut.clear_a.value) == 0:
            await tick(dut)
        dut.new_A.value = 0

        await tick(dut)
        while int(dut.done.value) == 0:
            await tick(dut) 

        C2 = ref_matrix_mul(A, B).flatten()
        assert int(dut.C.value) == pack(C2, 32), f"C:{int(dut.C.value)}, ref:{C2}. failed at iteration {i}"

async def check_results(dut, expected):
    for i, answer in enumerate(expected):
        while int(dut.done.value) == 1:
            await tick(dut)
        while int(dut.done.value) == 0:
            await tick(dut)

        assert int(dut.C.value) == answer, f"C:{int(dut.C.value)}, ref:{answer}. failed at iteration {i}"

async def send_a(dut, a_list):
    N = int(dut.N.value)
    for i, answer in enumerate(a_list):
        dut.we_a.value = 1
        for m in range(N):
            dut.waddr_a.value = m
            dut.wdata_a.value = pack(a_list[i][m].flatten(), 8)
            await tick(dut)
        dut.we_a.value = 0
        dut.new_A.value = 1
        while int(dut.clear_a.value) == 0:
            await tick(dut)
        dut.new_A.value = 0

async def send_b(dut, b_list):
    N = int(dut.N.value)
    for i, answer in enumerate(b_list):
        dut.we_b.value = 1
        for m in range(N):
            dut.waddr_b.value = m
            dut.wdata_b.value = pack(b_list[i][m].flatten(), 8)
            await tick(dut)
        dut.we_b.value = 0
        dut.new_B.value = 1
        while int(dut.clear_b.value) == 0:
            await tick(dut)
        dut.new_B.value = 0

@cocotb.test(timeout_time=1, timeout_unit='ms')
async def test_back_to_back(dut):
    await setup(dut)
    N = int(dut.N.value)
    rng = np.random.default_rng(0)
    a_list = []
    b_list = []
    c_list = []

    for i in range(20):
        A = rng.integers(-128, 128, size=(N, N))
        B = rng.integers(-128, 128, size=(N, N))
        C = ref_matrix_mul(A, B).flatten()

        a_list.append(A)
        b_list.append(B)
        c_list.append(pack(C, 32))

    checker = cocotb.start_soon(check_results(dut, c_list))
    cocotb.start_soon(send_a(dut, a_list))
    cocotb.start_soon(send_b(dut, b_list))

    await checker


