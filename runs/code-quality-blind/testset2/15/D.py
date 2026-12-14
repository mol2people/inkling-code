import numpy as np


def ols_hc3(X, y):
    """OLS estimates with the HC3 sandwich covariance. theta solves the
    normal equations through the Cholesky factor of X^T X (no explicit
    inverse); (X^T X)^-1 comes from triangular solves with that factor;
    leverage h_i = x_i^T (X^T X)^-1 x_i clipped to [0, 0.99]; cov =
    (X^T X)^-1 X^T diag(resid^2/(1-h)^2) X (X^T X)^-1, symmetrized.
    Returns (theta (p,), cov (p,p), resid (n,), df = n - p)."""
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float).ravel()
    n, p = X.shape
    A = X.T @ X
    L = np.linalg.cholesky(A)
    w = np.linalg.solve(L, X.T @ y)
    theta = np.linalg.solve(L.T, w)
    Ainv = np.linalg.solve(L.T, np.linalg.solve(L, np.eye(p)))
    resid = y - X @ theta
    H = X @ Ainv
    h = np.einsum('ij,ij->i', H, X)
    h = np.clip(h, 0.0, 0.99)
    wts = (resid ** 2) / (1.0 - h) ** 2
    meat = X.T @ (X * wts[:, None])
    cov = Ainv @ meat @ Ainv
    cov = 0.5 * (cov + cov.T)
    return theta, cov, resid, int(n - p)