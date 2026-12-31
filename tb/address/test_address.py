import numpy as np
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import Timer

@cocotb.test()
async def test_address(dut):
    N = int(dut.N.value)
    #Case WAIT
    dut.load.value = 0
    dut.compute.value = 0
    dut.load_count.value = 0
    dut.compute_count.value = 0
    await Timer(1, unit='ns')
    assert int(dut.addr_a.value) == 0, f"With addr in WAIT {int(dut.addr_a.value)}."
    assert int(dut.addr_b.value) == (N - 1), f"Real addr in WAIT {(N - 1)} and the value being {int(dut.addr_b.value)}."
    assert int(dut.real_row.value) == 0, f"With real_row in WAIT {int(dut.real_row.value)}."

    #Case LOAD
    dut.load.value = 1
    dut.compute.value = 0
    dut.load_count.value = 0
    dut.compute_count.value = 0
    await Timer(1, unit='ns')
    for count in range(N):
        dut.load_count.value = count
        await Timer(1, unit='ns')
        assert int(dut.addr_a.value) == 0, f"With addr in LOAD {int(dut.addr_a.value)}."
        if count < N - 1:
            assert int(dut.addr_b.value) == (N - 2 - count), f"failed in LOAD on iteration {count}, with real addr {(N - 2 - count)} and the value being {int(dut.addr_b.value)}."
        assert int(dut.real_row.value) == 0, f"With real_row in LOAD{int(dut.real_row.value)}."

    #Case COMPUTE
    dut.load.value = 0
    dut.compute.value = 1
    dut.load_count.value = 0
    await Timer(1, unit='ns')
    for count in range(3 * N - 2):
        dut.compute_count.value = count 
        await Timer(1, unit='ns')
        expected_a = (0 if count == (3 * N - 3) else (count + 1) % N)
        assert int(dut.addr_a.value) == expected_a, f"failed in COMPUTE on iteration {count}, with real addr {((count + 1) % N)} and the value being {int(dut.addr_a.value)}."
        assert int(dut.addr_b.value) == (N - 1), f"With addr in COMPUTE {int(dut.addr_b.value)}."
        assert int(dut.real_row.value) == int(count < N), f"With real_row in COMPUTE {int(dut.real_row.value)}."

    #Case 11
    dut.load.value = 1
    dut.compute.value = 1
    dut.load_count.value = 0
    dut.compute_count.value = 0
    for count in range(N):
            lc = count
            cc = count + 1
            dut.load_count.value = lc
            dut.compute_count.value = cc
            await Timer(1, unit='ns')
            expected_a = (0 if cc == (3 * N - 3) else (cc + 1) % N)
            assert int(dut.addr_a.value) == expected_a, f"failed in COMPUTE on iteration {cc}, with real addr {((cc + 1) % N)} and the value being {int(dut.addr_a.value)}."
            if lc < N - 1:
                        assert int(dut.addr_b.value) == (N - 2 - lc), f"failed in LOAD on iteration {lc}, with real addr {(N - 2 - lc)} and the value being {int(dut.addr_b.value)}."
            assert int(dut.real_row.value) == int(cc < N), f"With real_row in COMPUTE {int(dut.real_row.value)}."