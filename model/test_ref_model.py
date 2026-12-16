import numpy as np
import pytest
from ref_model import ref_matrix_mul


def manual_matmul(A, B):
    mNum = A.shape[0]
    kNum = A.shape[1]
    nNum = B.shape[1]

    C = [[0 for _ in range(nNum)] for _ in range(mNum)]

    for m in range(0, mNum):
        for n in range(0, nNum):
            for k in range(0, kNum):
                C[m][n] += int(A[m][k]) * int(B[k][n])

    return C

def random_matrix_gen(rng):
    m, k, n = rng.integers(1, 17, size=3)
    A = rng.integers(-128, 128, size=(m, k))
    B = rng.integers(-128, 128, size=(k, n))
    return A, B

def test_wraparound_narrow():
    A = np.array([[-128 for _ in range(8)] for _ in range(8)])
    B = np.array([[-128 for _ in range(8)] for _ in range(8)])

    C1 = ref_matrix_mul(A, B)

    assert np.all(C1 == 131072), "expected 131072"
    assert C1.shape == (8, 8), "expected 8x8"
    assert C1.dtype == np.int32, "expected int32"

def test_random_cases():
    rng = np.random.default_rng(seed=0)
    for i in range(1000):
        A, B = random_matrix_gen(rng)
        C1 = manual_matmul(A, B)
        C2 = ref_matrix_mul(A, B)
        a_shape = A.shape
        b_shape = B.shape
        assert np.array_equal(C1, C2), f"failed on iteration {i}, with A shape:{a_shape}, and B shape:{b_shape}."

def test_unsigned():
    A = np.array([[-128 for _ in range(8)] for _ in range(8)])
    B = np.array([[127 for _ in range(8)] for _ in range(8)])
    
    C1 = ref_matrix_mul(A, B)

    assert np.all(C1 == -130048), "expected -130048"
    assert C1.shape == (8, 8), "expected 8x8"
    assert C1.dtype == np.int32, "expected int32"

def test_diff_dimensions():
    A = np.arange(0, 12).reshape(3, 4)
    B = np.arange(12, 20).reshape(4, 2)

    C1 = manual_matmul(A, B)
    C2 = ref_matrix_mul(A, B)

    c1_shape = (np.array(C1)).shape
    assert np.array_equal(C1, C2), f"failed with C1 shape:{c1_shape}, C2 shape:{C2.shape}."

def test_asymmetric_times_identity():
    A = np.arange(0, 16).reshape(4, 4)
    B = np.identity(4, dtype=np.int8)

    C = ref_matrix_mul(A, B)

    assert np.array_equal(C, A), f"failed C should equal A. C:{C}"

#This can only happen in hardware from states
def test_leftover_sum():
    A = np.array([[-128 for _ in range(8)] for _ in range(8)])
    B = np.array([[-128 for _ in range(8)] for _ in range(8)])

    C1 = ref_matrix_mul(A, B)

    B = np.array([[0 for _ in range(8)] for _ in range(8)])

    C2 = ref_matrix_mul(A, B)

    assert np.all(C2 == 0), f"expected all 0, C2: {C2}"

def test_int_upper_limit():
    A = np.arange(113, 129).reshape(4, 4)
    B = np.identity(4, dtype=np.int8)

    with pytest.raises(ValueError):
        C = ref_matrix_mul(A, B)

def test_int_lower_limit():
    A = np.identity(4, dtype=np.int8)
    B = np.arange(-114, -130, -1).reshape(4, 4)

    with pytest.raises(ValueError):
        C = ref_matrix_mul(A, B)

def test_float_A():
    A = np.arange(0, 16).reshape(4, 4) + 0.5
    B = np.identity(4, dtype=np.int8)
    with pytest.raises(ValueError):
        C = ref_matrix_mul(A, B)    


def test_float_B():
    A = np.identity(4, dtype=np.int8)    
    B = np.arange(0, 16).reshape(4, 4) + 0.5
    with pytest.raises(ValueError):
        C = ref_matrix_mul(A, B)

def test_k_bound():
    A = np.ones((1, 65537), dtype=int)
    B = np.ones((65537, 1), dtype=int)
    with pytest.raises(ValueError):
        C = ref_matrix_mul(A, B)

def test_worst_k():
    A = np.full((1, 65536), -128, dtype=np.int8)
    B = np.full((65536, 1), -128, dtype=np.int8)

    C1 = ref_matrix_mul(A, B)

    assert np.all(C1 == 2**30), "expected 2^30"
    assert C1.shape == (1, 1), "expected 1x1"
    assert C1.dtype == np.int32, "expected int32"

def test_dimension1DA():
    A = np.arange(4)
    B = np.arange(0, 16).reshape(4, 4)
    with pytest.raises(ValueError):
        C = ref_matrix_mul(A, B)

def test_dimension3DB():
    A = np.ones((4, 4), dtype=int)
    B = np.ones((4, 4, 4), dtype=int)
    with pytest.raises(ValueError):
        C = ref_matrix_mul(A, B)

def test_0dimensionA():
    A = np.ones((0, 4), dtype=int)
    B = np.ones((4, 4), dtype=int)
    with pytest.raises(ValueError, match="0 as any"):
        C = ref_matrix_mul(A, B)

def test_0dimensionB():
    A = np.ones((4, 4), dtype=int)
    B = np.ones((4, 0), dtype=int)
    with pytest.raises(ValueError, match="0 as any"):
        C = ref_matrix_mul(A, B)

def test_diffk():
    A = np.ones((4, 2), dtype=int)
    B = np.ones((3, 5), dtype=int)
    with pytest.raises(ValueError, match="A col count doesnt equal B row count"):
        C = ref_matrix_mul(A, B)