import numpy as np

def se(X, V):
    """Standard errors of predictions with coefficient covariance V.

    For each row x of X, var(x @ beta) = x^T V x. Computed by contracting
    X @ V with X elementwise in O(n*p^2) time and O(n*p) memory (no n x n array).
    Negative variances are clipped to zero before the square root, yielding
    nonnegative standard errors; otherwise double-precision IEEE arithmetic.
    """
    X = np.asarray(X, dtype=np.float64)
    V = np.asarray(V, dtype=np.float64)
    n, p = X.shape
    if V.shape != (p, p):
        raise ValueError("V must have shape (p, p)")
    var = (X @ V * X).sum(axis=1)
    var = np.maximum(var, 0.0)
    return np.sqrt(var)
