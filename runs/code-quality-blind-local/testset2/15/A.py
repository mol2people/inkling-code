import numpy as np


def _solve_lower(L, R):
    p = L.shape[0]
    R = np.asarray(R)
    if R.ndim == 1:
        R = R.reshape(p, 1)
    Y = np.empty_like(R)
    for j in range(p):
        if j == 0:
            Y[j] = R[j] / L[j, j]
        else:
            Y[j] = (R[j] - L[j, :j] @ Y[:j]) / L[j, j]
    return Y


def _solve_upper(U, R):
    p = U.shape[0]
    R = np.asarray(R)
    if R.ndim == 1:
        R = R.reshape(p, 1)
    Y = np.empty_like(R)
    for j in range(p - 1, -1, -1):
        if j == p - 1:
            Y[j] = R[j] / U[j, j]
        else:
            Y[j] = (R[j] - U[j, j + 1:] @ Y[j + 1:]) / U[j, j]
    return Y


def ols_hc3(X, y):
    """Return (theta, cov, resid, df) for full-column-rank X."""
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float).ravel()
    n, p = X.shape
    if y.shape[0] != n:
        raise ValueError("y must have length n")

    G = X.T @ X
    L = np.linalg.cholesky(G)          # lower Cholesky, G = L L^T
    W = _solve_lower(L, X.T)           # W = L^{-1} X^T, shape (p, n)

    theta = _solve_upper(L.T, (W @ y).reshape(p, 1))[:, 0]
    h = np.sum(W * W, axis=0)
    h = np.clip(h, 0.0, 0.99)
    resid = y - X @ theta
    w = resid * resid / ((1.0 - h) ** 2)

    B = _solve_upper(L.T, W)           # B = G^{-1} X^T, shape (p, n)
    C = B.T                            # C = X G^{-1}, shape (n, p)
    cov = B @ (C * w[:, None])
    cov = 0.5 * (cov + cov.T)

    df = int(n - p)
    return theta, cov, resid, df
