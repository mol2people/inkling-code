import numpy as np


def se(X, V):
    X = np.asarray(X, dtype=np.float64)
    V = np.asarray(V, dtype=np.float64)
    # Variance of predictions: diag(X V X^T) == row-wise (X V) * X summed
    var = np.sum((X @ V) * X, axis=1)
    return np.sqrt(np.maximum(var, 0.0))
