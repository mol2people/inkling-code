import numpy as np


def ols_hc3(X, y):
    """OLS with HC3 (degrees-of-freedom-corrected) covariance.

    For a full-column-rank design X (n, p): theta from least squares,
    resid = y - X theta, leverage h_i = x_i^T (X^T X)^-1 x_i clipped to
    [0, 0.99], and HC3 covariance
    (X^T X)^-1 X^T diag(resid_i^2/(1-h_i)^2) X (X^T X)^-1. The Gram
    inverse is obtained from the Cholesky factorization of X^T X (two
    triangular solves), not an explicit inverse. Returns
    (theta, cov, resid, df) with shapes (p,), (p, p), (n,) and an int
    df = n - p; cov is symmetric. Inputs are preserved.
    """
    X = np.asarray(X, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    n, p = X.shape
    L = np.linalg.cholesky(X.T @ X)
    A = np.linalg.solve(L.T, np.linalg.solve(L, np.eye(p)))
    theta = np.linalg.solve(L.T, np.linalg.solve(L, X.T @ y))
    resid = y - X @ theta
    h = np.einsum('ik,kj,ij->i', X, A, X)
    h = np.clip(h, 0.0, 0.99)
    w = resid ** 2 / (1.0 - h) ** 2
    XA = X @ A
    cov = XA.T @ (XA * w[:, None])
    cov = 0.5 * (cov + cov.T)
    return theta, cov, resid, int(n - p)