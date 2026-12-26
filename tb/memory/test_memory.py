import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer
import numpy as np

async def tick(dut, n=1):
    for _ in range(n):
        await RisingEdge(dut.clk)
        await Timer(1, unit='ns')
        
async def setup(dut):
    dut.we.value = 0
    dut.wdata.value = 0
    dut.waddr.value = 0
    dut.raddr.value = 0
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())  
    await RisingEdge(dut.clk) 

@cocotb.test()
async def test_write_enable(dut):
    await setup(dut)
    dut.wdata.value = 127
    dut.waddr.value = 1
    dut.raddr.value = 1
    dut.we.value = 1
    await tick(dut)
    dut.we.value = 0
    await tick(dut)
    assert int(dut.rdata.value) == 127, f"The value written was, {dut.wdata.value}, while the value read is {dut.rdata.value}."
    dut.wdata.value = -128
    await tick(dut, 2)
    assert int(dut.rdata.value) == 127, f"The value written was, {dut.wdata.value}, while the value should've been 127."

@cocotb.test()
async def test_addr(dut):
    await setup(dut)
    depth = int(dut.DEPTH.value)
    rng = np.random.default_rng(seed=0)
    values = rng.integers(-128, 128, size=depth)
    addr = np.arange(depth)
    dut.we.value = 1
    print(values)
    await tick(dut)
    for i in addr:
        dut.waddr.value = int(i)
        dut.wdata.value = int(values[i])
        await tick(dut)
    dut.we.value = 0

    for i in addr:
        dut.raddr.value = int(i)
        await tick(dut)
        assert int(dut.rdata.value.to_signed()) == values[i], f"Failed on address {i}, data read is {dut.rdata.value.to_signed()}"


@cocotb.test()
async def test_read_delay(dut):
    await setup(dut)
    dut.wdata.value = 55
    dut.waddr.value = 5
    dut.raddr.value = 5
    dut.we.value = 1
    await tick(dut)

@cocotb.test()
async def test_read_delay(dut):
    await setup(dut)
    dut.wdata.value = 55
    dut.waddr.value = 5
    dut.raddr.value = 5
    dut.we.value = 1
    await tick(dut)
    dut.wdata.value = 100
    await tick(dut)
    assert int(dut.rdata.value) == 55, f"The value written was, {int(dut.rdata.value)}, which was written at the same time it was sent in."
    