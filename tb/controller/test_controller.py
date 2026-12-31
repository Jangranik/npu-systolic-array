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
    dut.new_B.value = 1
    dut.new_A.value = 1
    for t in range(4 * N + 1):
        assert int(dut.load.value) == int(1 <= t <= N), f"load is wrong at t={t}"
        assert int(dut.swap.value) == int(t == N + 1), f"swap is wrong at t={t}"
        assert int(dut.compute.value) == int((N+2) <= t <= (4 * N - 1)), f"compute is wrong at t={t}"
        if t == 1:
            dut.new_B.value = 0
        if t == N + 2:
            dut.new_A.value = 0
        await tick(dut)


@cocotb.test()
async def test_clearb(dut):
    await setup(dut)
    N = int(dut.N.value)
    dut.new_B.value = 1
    for t in range(N+2):
        assert int(dut.load.value) == int(1 <= t <= N), f"load is wrong at t={t}"
        assert int(dut.clear_b.value) == int(t == N), f"clear_b is wrong at t={t}"
        if t == N:
            dut.new_B.value = 0
        assert int(dut.swap.value) == 0, f"swap is wrong at t={t}"
        await tick(dut)

    dut.new_B.value = 1
    for t in range(5):
        assert int(dut.load.value) == 0, f"load is wrong"
        await tick(dut)
    dut.new_A.value = 1
    await Timer(1, unit='ns')
    assert int(dut.swap.value) == 1, f"swap is wrong"

@cocotb.test()
async def test_cleara(dut):
    await setup(dut)
    N = int(dut.N.value)
    dut.new_A.value = 1
    for t in range(3 * N):
        assert int(dut.swap.value) == 0, f"swap is wrong at t={t}"
        assert int(dut.load.value) == 0, f"load is wrong at t={t}"
        assert int(dut.clear_a.value) == int(t == N), f"clear_a is wrong at t={t}"
        assert int(dut.compute.value) == int(1 <= t < 3 * N - 1), f"compute is wrong at t={t}"
        if int(dut.compute_count.value) == N - 1:
            dut.new_A.value = 0
        await tick(dut)




@cocotb.test()
async def test_reset(dut):
    await setup(dut)
    N = int(dut.N.value)
    dut.new_B.value = 1
    
    await tick(dut, N - 1)

    assert int(dut.load.value) == 1, f"load is wrong"
    dut.reset.value = 1
    await tick(dut)
    dut.reset.value = 0
    assert int(dut.swap.value) == 0, f"swap is wrong"
    assert int(dut.load.value) == 0, f"load is wrong"
    assert int(dut.compute.value) == 0, f"compute is wrong"
    assert int(dut.clear_a.value) == 0, f"clear_a is wrong"
    assert int(dut.clear_b.value) == 0, f"clear_b is wrong"
    



    