import numpy as np

def se(X, V):
    X = np.asarray(X, dtype=float)
    V = np.asarray(V, dtype=float)
    var = np.einsum('ij,ij->i', X @ V, X)
    return np.sqrt(np.maximum(var, 0.0))