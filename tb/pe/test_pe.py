import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer
import numpy as np

async def setup(dut):
    dut.a_in.value = 0
    dut.b_in.value = 0
    dut.sum_in.value = 0
    dut.load.value = 0
    dut.compute.value = 0
    dut.swap.value = 0
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())  # start the clock
    dut.reset.value = 1
    await RisingEdge(dut.clk)                                  # reset happens on this edge
    dut.reset.value = 0

async def load_weight(dut, value):
    dut.load.value = 1
    dut.b_in.value = value
    await RisingEdge(dut.clk)      
    await Timer(1, unit="ns")
    dut.load.value = 0
    dut.swap.value = 1
    await RisingEdge(dut.clk)      
    await Timer(1, unit="ns")
    dut.swap.value = 0

@cocotb.test()
async def test_unsigned(dut):
    await setup(dut)
    dut.sum_in.value = 0      
    await load_weight(dut, 3)
    dut.a_in.value = -2
    dut.compute.value = 1
    await RisingEdge(dut.clk)
    await Timer(1, unit="ns") 
    assert dut.sum_out.value.to_signed() == -6, f"got {dut.sum_out.value.to_signed()}"

@cocotb.test()
async def test_flipped_polarity(dut):
    await setup(dut)
    await load_weight(dut, 5)
    dut.compute.value = 1
    dut.sum_in.value = 0
    dut.a_in.value = 2
    dut.b_in.value = 0
    await RisingEdge(dut.clk)
    await Timer(1, unit="ns") 
    assert dut.sum_out.value.to_signed() == 10, f"got {dut.sum_out.value.to_signed()}"
    assert dut.b_out.value.to_signed() == 5, f"got {dut.b_out.value.to_signed()}"

@cocotb.test()
async def test_double_buffer(dut):
    await setup(dut)
    await load_weight(dut, 5)
    dut.compute.value = 1
    dut.sum_in.value = 0
    dut.a_in.value = 2

    dut.load.value = 1
    dut.b_in.value = 3
    await RisingEdge(dut.clk)      
    await Timer(1, unit="ns")
    dut.load.value = 0
    dut.swap.value = 1
    assert dut.b_out.value.to_signed() == 3, f"got {dut.b_out.value.to_signed()}"
    await RisingEdge(dut.clk)      
    await Timer(1, unit="ns")
    dut.swap.value = 0

    assert dut.sum_out.value.to_signed() == 10, f"got {dut.sum_out.value.to_signed()}"
    assert dut.b_out.value.to_signed() == 3, f"got {dut.b_out.value.to_signed()}"
    await RisingEdge(dut.clk)
    await Timer(1, unit="ns") 
    assert dut.sum_out.value.to_signed() == 6, f"got {dut.sum_out.value.to_signed()}"

@cocotb.test()
async def test_wrongedge(dut):
    await setup(dut)
    await load_weight(dut, 5)
    dut.compute.value = 1
    dut.sum_in.value = 0
    dut.a_in.value = 2
    assert dut.a_out.value.to_signed() == 0, f"got {dut.a_out.value.to_signed()}"
    await RisingEdge(dut.clk)    
    await Timer(1, unit="ns")
    assert dut.a_out.value.to_signed() == 2, f"got {dut.a_out.value.to_signed()}"
    await Timer(3, unit="ns")
    dut.a_in.value = 7
    await RisingEdge(dut.clk)    
    await Timer(1, unit="ns") 
    assert dut.a_out.value.to_signed() == 7, f"got {dut.a_out.value.to_signed()}"

@cocotb.test()
async def test_reset(dut):
    await setup(dut)
    await load_weight(dut, 5)
    dut.compute.value = 1
    dut.sum_in.value = 3
    dut.a_in.value = 2
    
    await RisingEdge(dut.clk)    
    await Timer(1, unit="ns")
    dut.reset.value = 1
    await Timer(3, unit="ns")
    assert dut.a_out.value.to_signed() == 2, f"got {dut.a_out.value.to_signed()}"
    assert dut.b_out.value.to_signed() == 5, f"got {dut.b_out.value.to_signed()}"
    assert dut.sum_out.value.to_signed() == 13, f"got {dut.sum_out.value.to_signed()}"
    await RisingEdge(dut.clk)    
    await Timer(1, unit="ns")
    assert dut.a_out.value.to_signed() == 0, f"got {dut.a_out.value.to_signed()}"
    assert dut.b_out.value.to_signed() == 0, f"got {dut.b_out.value.to_signed()}"
    assert dut.sum_out.value.to_signed() == 0, f"got {dut.sum_out.value.to_signed()}"

@cocotb.test()
async def test_random(dut):
    await setup(dut)
    rng = np.random.default_rng(seed=0)
    for i in range(1000):
        a = rng.integers(-128, 128, dtype=np.int8)
        b = rng.integers(-128, 128, dtype=np.int8)
        sum_in = rng.integers(-2**30, 2**30-1, dtype=np.int32)
        await load_weight(dut, int(b))
        dut.compute.value = 1
        dut.sum_in.value = int(sum_in)
        dut.a_in.value = int(a)
        await RisingEdge(dut.clk)
        await Timer(1, unit="ns") 
        expected_sum_out = int(sum_in) + int(a) * int(b)
        assert dut.sum_out.value.to_signed() == expected_sum_out, f"failed on iteration {i}, with a:{a}, b:{b}, sum_in:{sum_in}. got {dut.sum_out.value.to_signed()}"

@cocotb.test()
async def test_hold(dut):
    await setup(dut)
    await load_weight(dut, 5)
    dut.compute.value = 1
    dut.sum_in.value = 3
    dut.a_in.value = 2
    
    await RisingEdge(dut.clk)    
    await Timer(1, unit="ns")
    dut.sum_in.value = 4
    dut.a_in.value = 3
    dut.compute.value = 0
    assert dut.a_out.value.to_signed() == 2, f"got {dut.a_out.value.to_signed()}"
    assert dut.b_out.value.to_signed() == 5, f"got {dut.b_out.value.to_signed()}"
    assert dut.sum_out.value.to_signed() == 13, f"got {dut.sum_out.value.to_signed()}"
    await RisingEdge(dut.clk)    
    await Timer(1, unit="ns")
    assert dut.a_out.value.to_signed() == 2, f"got {dut.a_out.value.to_signed()}"
    assert dut.b_out.value.to_signed() == 5, f"got {dut.b_out.value.to_signed()}"
    assert dut.sum_out.value.to_signed() == 13, f"got {dut.sum_out.value.to_signed()}"

