import numpy as np

def se(X, V):
    """Standard errors of predictions with coefficient covariance V.

    se_i = sqrt(x_i^T V x_i); negative variances are clipped to zero.
    Complexity O(n p^2) (dominated by X @ V); memory O(n p), no n x n array.
    """
    X = np.asarray(X, dtype=np.float64)
    V = np.asarray(V, dtype=np.float64)
    t = X @ V
    var = (X * t).sum(axis=1)
    np.maximum(var, 0.0, out=var)
    return np.sqrt(var)