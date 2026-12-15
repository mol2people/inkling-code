import numpy as np


def _solve_lower(L, B):
    n, m = B.shape
    Y = np.empty_like(B)
    for j in range(m):
        col = Y[:, j]
        for i in range(n):
            s = B[i, j]
            if i > 0:
                s -= L[i, :i] @ col[:i]
            col[i] = s / L[i, i]
    return Y


def reml(y, X, A, D, s):
    y = np.asarray(y, dtype=float).reshape(-1)
    X = np.asarray(X, dtype=float)
    A = np.asarray(A, dtype=float)
    D = np.asarray(D, dtype=float)
    n, p = X.shape

    V = np.exp(s) * A + D
    L = np.linalg.cholesky(V)

    W = _solve_lower(L, y[:, None])[:, 0]
    Z = _solve_lower(L, X)

    Q, R = np.linalg.qr(Z, mode='reduced')
    U = Q.T @ W
    res_energy = float(np.dot(W, W) - np.dot(U, U))
    if res_energy < 0.0:
        res_energy = 0.0

    logV = 2.0 * np.sum(np.log(np.diag(L)))
    logXX = 2.0 * np.sum(np.log(np.abs(np.diag(R))))

    nll = 0.5 * logV - 0.5 * logXX + 0.5 * res_energy + 0.5 * (n - p) * np.log(2.0 * np.pi)
    return float(nll)
