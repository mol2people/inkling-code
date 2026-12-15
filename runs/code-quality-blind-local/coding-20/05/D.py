import numpy as np


def se(X, V):
    """Standard errors of predictions X @ beta_hat with coefficient covariance V.

    The variance of prediction i is x_i' V x_i, evaluated row-wise through the
    (n, p) intermediate X @ V, so no n by n array is ever allocated. Negative
    variances arising from floating-point roundoff are clipped to zero before
    the square root, so the result is always real and nonnegative. Inputs are
    converted to float64 (copied) and never modified; all arithmetic is
    double precision.
    """
    X = np.asarray(X, dtype=np.float64)
    V = np.asarray(V, dtype=np.float64)
    quad = np.einsum('ij,ij->i', X @ V, X, optimize=True)
    np.maximum(quad, 0.0, out=quad)
    return np.sqrt(quad)
