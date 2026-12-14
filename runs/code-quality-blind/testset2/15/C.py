import numpy as np

def ols_hc3(X, y):
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    n, p = X.shape
    theta = np.linalg.lstsq(X, y, rcond=None)[0]
    resid = y - X @ theta
    L = np.linalg.cholesky(X.T @ X)               # X'X = L L'
    W = np.linalg.solve(L, X.T)                   # L^-1 X'  (p, n)
    h = np.clip(np.einsum('ij,ij->j', W, W), 0.0, 0.99)
    M = np.linalg.solve(L.T, W)                   # (X'X)^-1 X'
    w = (resid / (1.0 - h)) ** 2
    cov = (M * w) @ M.T
    cov = 0.5 * (cov + cov.T)
    return theta, cov, resid, int(n - p)