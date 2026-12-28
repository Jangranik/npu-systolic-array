import numpy as np
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import Timer

@cocotb.test()
async def test_address(dut):
    N = int(dut.N.value)
    #Case WAIT
    dut.clear_a.value = 0
    dut.clear_b.value = 0
    dut.count.value = 0
    await Timer(1, unit='ns')
    assert int(dut.addr_a.value) == 0, f"With addr in WAIT {int(dut.addr_a.value)}."
    assert int(dut.addr_b.value) == (N - 1), f"Real addr in WAIT {(N - 1)} and the value being {int(dut.addr_b.value)}."
    assert int(dut.real_row.value) == 0, f"With real_row in WAIT {int(dut.real_row.value)}."

    #Case LOAD
    dut.clear_a.value = 0
    dut.clear_b.value = 1
    await Timer(1, unit='ns')
    for count in range(N):
        dut.count.value = count
        await Timer(1, unit='ns')
        assert int(dut.addr_a.value) == 0, f"With addr in LOAD {int(dut.addr_a.value)}."
        if count < N - 1:
            assert int(dut.addr_b.value) == (N - 2 - count), f"failed in LOAD on iteration {count}, with real addr {(N - 2 - count)} and the value being {int(dut.addr_b.value)}."
        assert int(dut.real_row.value) == 0, f"With real_row in LOAD{int(dut.real_row.value)}."

    #Case COMPUTE
    dut.clear_a.value = 1
    dut.clear_b.value = 0
    await Timer(1, unit='ns')
    for count in range(3 * N - 2):
        dut.count.value = count 
        await Timer(1, unit='ns')
        assert int(dut.addr_a.value) == (count + 1) % N, f"failed in COMPUTE on iteration {count}, with real addr {((count + 1) % N)} and the value being {int(dut.addr_a.value)}."
        assert int(dut.addr_b.value) == 0, f"With addr in COMPUTE {int(dut.addr_b.value)}."
        assert int(dut.real_row.value) == int(count < N), f"With real_row in COMPUTE {int(dut.real_row.value)}."
    