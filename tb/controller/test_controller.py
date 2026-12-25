import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer


async def tick(dut, n=1):
    for _ in range(n):
        await RisingEdge(dut.clk)
        await Timer(1, unit='ns')

async def setup(dut):
    dut.new_A.value = 0
    dut.new_B.value = 0
    dut.reset.value = 1
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    await tick(dut)
    dut.reset.value = 0


@cocotb.test()
async def test_mode(dut):
    await setup(dut)
    N = int(dut.N.value)
    dut.new_A.value = 1
    dut.new_B.value = 1
    assert int(dut.mode_cl.value) == 1, f"Mode is: {dut.mode_cl.value}."
    await tick(dut)
    assert int(dut.mode_cl.value) == 0, f"Mode is: {dut.mode_cl.value}."
    await tick(dut, N - 1)
    assert int(dut.mode_cl.value) == 0, f"Mode is: {dut.mode_cl.value}."
    await tick(dut)
    assert int(dut.mode_cl.value) == 1, f"Mode is: {dut.mode_cl.value}."
    await tick(dut, 3 * N - 3)
    assert int(dut.clear_a.value) == 1, f"Clear a is: {dut.clear_a.value}."
    await tick(dut)
    assert int(dut.clear_a.value) == 0, f"Clear a is: {dut.clear_a.value}."

@cocotb.test()
async def test_clearb(dut):
    await setup(dut)
    N = int(dut.N.value)
    dut.new_A.value = 0
    dut.new_B.value = 1
    await tick(dut)
    assert int(dut.clear_b.value) == 1, f"Clear b is: {dut.clear_b.value}."
    dut.new_B.value = 0 if dut.clear_b.value == 1 else 1
    await tick(dut, N)
    assert int(dut.mode_cl.value) == 1 and int(dut.clear_a.value) != 1, f"Mode is: {dut.mode_cl.value}. Clear a is: {dut.clear_a.value}."
    await tick(dut)
    assert int(dut.mode_cl.value) == 1 and int(dut.clear_a.value) != 1, f"Mode is: {dut.mode_cl.value}. Clear a is: {dut.clear_a.value}."

@cocotb.test()
async def test_cleara(dut):
    await setup(dut)
    N = int(dut.N.value)
    dut.new_A.value = 1
    dut.new_B.value = 0
    await tick(dut)
    assert int(dut.clear_a.value) == 1, f"Clear a is: {dut.clear_a.value}."
    dut.new_A.value = 0 if dut.clear_a.value == 1 else 1
    await tick(dut, 3 * N - 2)
    assert int(dut.clear_a.value) != 1 and int(dut.clear_b.value) != 1, f"Clear a is: {dut.clear_a.value}. Clear b is: {dut.clear_b.value}."
    await tick(dut)
    assert int(dut.clear_a.value) != 1 and int(dut.clear_b.value) != 1, f"Clear a is: {dut.clear_a.value}. Clear b is: {dut.clear_b.value}."

@cocotb.test()
async def test_reset(dut):
    await setup(dut)
    dut.new_A.value = 1
    dut.new_B.value = 1
    await tick(dut)
    assert int(dut.clear_b.value) == 1, "Failed: not in state LOAD."
    dut.reset.value = 1
    await tick(dut)
    dut.reset.value = 0
    assert int(dut.clear_a.value) != 1 and int(dut.clear_b.value) != 1 and int(dut.mode_cl.value) == 1, f"Clear a is: {dut.clear_a.value}. Clear b is: {dut.clear_b.value}. Mode is: {dut.mode_cl.value}"

    