import numpy as np

def ref_matrix_mul(A, B):
    """
    Input: two matrices A(M x K) and B(K x N).
    Output: matrix C(M x N) which is A multiplied by B with dtype int32.
    Raises: ValueError if A and B are not 2D, or if any of the dimensions is 0, or if the two Ks are unequal, 
    or if K > 65536, or if the dtype of A and B is not integers, or if the values in A and B are not in the range [-128,127]
    """

    numA = np.asarray(A)
    numB = np.asarray(B)
    if numA.ndim != 2 or numB.ndim != 2:
        raise ValueError("The matrices must be two dimensional.")
    if 0 in numA.shape or 0 in numB.shape:
        raise ValueError("0 as any")
    if numA.shape[1] != numB.shape[0]: 
        raise ValueError("A col count doesnt equal B row count")
    if numB.shape[0] > 65536:
        raise ValueError("K is greater than 65536.")
    if not np.issubdtype(numA.dtype, np.integer) or not np.issubdtype(numB.dtype, np.integer):
        raise ValueError("Values can only be integers.")
    if np.max(numA) > 127 or np.max(numB) > 127:
        raise ValueError("Values cannot be greater than 127.")
    if np.min(numA) < -128 or np.min(numB) < -128:
        raise ValueError("Values cannot be less than -128.") 
    numA_int32 = numA.astype(np.int32)
    numB_int32 = numB.astype(np.int32)

    return numA_int32 @ numB_int32

    