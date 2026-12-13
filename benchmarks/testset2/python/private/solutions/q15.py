import numpy as np


def ols_hc3(X, y):
    X = np.asarray(X, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    n, p = X.shape
    xtx = X.T @ X
    L = np.linalg.cholesky(xtx)
    eye = np.eye(p)
    xtx_inv = np.linalg.solve(L.T, np.linalg.solve(L, eye))
    theta = xtx_inv @ (X.T @ y)
    resid = y - X @ theta
    h = np.einsum("ij,jk,ik->i", X, xtx_inv, X)
    h = np.clip(h, 0.0, 0.99)
    w = resid ** 2 / (1.0 - h) ** 2
    cov = xtx_inv @ (X.T @ (X * w[:, None])) @ xtx_inv
    return theta, cov, resid, int(n - p)
