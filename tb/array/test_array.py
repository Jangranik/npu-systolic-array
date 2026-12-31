import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "model"))
from ref_model import ref_matrix_mul
import numpy as np
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer


async def setup(dut):
    dut.a_in.value = 0
    dut.b_in.value = 0
    dut.sum_in.value = 0
    dut.load.value = 0
    dut.compute.value = 0
    dut.swap.value = 0
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())  
    dut.reset.value = 1
    await RisingEdge(dut.clk)                                 
    dut.reset.value = 0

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

def skew(A, t):
    A = np.array(A)
    skewed = [0] * A.shape[0]
    for k in range(A.shape[0]):
        if 0 <= t-k < A.shape[0]:
            skewed[k] = int(A[t-k][k])
    return skewed
            

async def load_weights(dut, B):
    dut.load.value = 1
    B = np.array(B)
    for i in range(B.shape[0]):
        dut.b_in.value = pack(B[B.shape[0] - i - 1], 8)
        await RisingEdge(dut.clk)
        await Timer(1, unit='ns')
    dut.load.value = 0
    dut.swap.value = 1
    await RisingEdge(dut.clk)
    await Timer(1, unit='ns')
    dut.swap.value = 0


async def compute(dut, A):
    dut.compute.value = 1
    A = np.array(A)
    N = A.shape[0]
    C = np.zeros((N, N), dtype=int)
    for t in range(3 * N - 2):
        a_port = skew(A, t)
        dut.a_in.value = pack(a_port, 8)
        await RisingEdge(dut.clk)
        await Timer(1, unit='ns')
        outs = unpack(dut.sum_out.value.to_unsigned(), 32, N)
        for j in range(N):
            if 0 <= t + 1 - N - j < N:
                C[t+1-N-j][j] = outs[j]
    dut.compute.value = 0    
    return C

@cocotb.test()
async def test_load(dut):
    await setup(dut)
    B = [
        [1, -2],
        [-3, 4]
    ]  
    await load_weights(dut, B)
    B = np.array(B)
    for r in range(B.shape[0]):
        for c in range(B.shape[1]):
            assert dut.pe_row[r].pe_col[c].PE.w.value.to_signed() == B[r][c] , f"got {dut.pe_row[r].pe_col[c].PE.w.value.to_signed()}, sent {B[r][c]}"        

@cocotb.test()
async def test_multiply(dut):
    await setup(dut)
    N = int(dut.N.value)
    A_zero = np.zeros((N, N), dtype=int)
    B_zero = np.zeros((N, N), dtype=int)
    A = np.array([
        [127, 0],
        [64, -128]
    ])
    B = np.array([
        [1, -2],
        [-3, 4]
    ])  
    A_zero[:2, :2] = A
    B_zero[:2, :2] = B
    await load_weights(dut, B_zero)
    C1 = await compute(dut, A_zero)

    C2 = ref_matrix_mul(A_zero, B_zero)

    assert np.array_equal(C1, C2), f"pe:{C1}, ref:{C2}"

@cocotb.test()
async def test_random(dut):
    await setup(dut)
    N = int(dut.N.value)
    rng = np.random.default_rng(0)
    for i in range(100):
        A = rng.integers(-128, 128, size=(N, N))
        B = rng.integers(-128, 128, size=(N, N))
        await load_weights(dut, B)
        C1 = await compute(dut, A)
        C2 = ref_matrix_mul(A, B)
        assert np.array_equal(C1, C2), f"pe:{C1}, ref:{C2}. failed at iteration {i}"

@cocotb.test()
async def test_double_buffer(dut):
    await setup(dut)
    N = int(dut.N.value)
    rng = np.random.default_rng(0)
    A1 = rng.integers(-128, 128, size=(N, N))
    B1 = rng.integers(-128, 128, size=(N, N))
    B2 = rng.integers(-128, 128, size=(N, N))
    await load_weights(dut, B1)
    dut.compute.value = 1
    N = A1.shape[0]
    C1 = np.zeros((N, N), dtype=int)
    for t in range(3 * N - 2):
        if t < N:
            dut.load.value = 1
            dut.b_in.value = pack(B2[B2.shape[0] - t - 1], 8)            
        if t == (3 * N - 3):
            dut.swap.value = 1
        a_port = skew(A1, t)
        dut.a_in.value = pack(a_port, 8)
        await RisingEdge(dut.clk)
        await Timer(1, unit='ns')
        dut.load.value = 0
        outs = unpack(dut.sum_out.value.to_unsigned(), 32, N)
        for j in range(N):
            if 0 <= t + 1 - N - j < N:
                C1[t+1-N-j][j] = outs[j]
    dut.compute.value = 0
    dut.swap.value = 0


    C2 = ref_matrix_mul(A1, B1)

    assert np.array_equal(C1, C2), f"pe:{C1}, ref:{C2}"

    A2 = rng.integers(-128, 128, size=(N, N))
    C3 = await compute(dut, A2)

    C4 = ref_matrix_mul(A2, B2)

    assert np.array_equal(C3, C4), f"pe:{C3}, ref:{C4}"
