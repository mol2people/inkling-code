import numpy as np


def _chol_inverse(L):
    """Inverse of the PSD matrix L^T L via triangular solves (never forms an inverse directly)."""
    p = L.shape[0]
    K = np.zeros((p, p))
    for j in range(p):
        rhs = np.zeros(p)
        rhs[j] = 1.0
        z = np.linalg.solve(L, rhs)        # solve L z = rhs
        K[:, j] = np.linalg.solve(L.T, z)  # solve L^T K[:,j] = z
    return K


def ols_hc3(X, y):
    """
    OLS with HC3 covariance.

    theta = (X^T X)^{-1} X^T y ; resid = y - X theta
    h_i = x_i^T (X^T X)^{-1} x_i, clipped to [0, 0.99]
    cov = (X^T X)^{-1} X^T diag(resid_i^2 / (1 - h_i)^2) X (X^T X)^{-1}
    df = n - p.

    (X^T X)^{-1} is obtained from a Cholesky factorization (L of X^T X), not an explicit inverse.

    Complexity: O(np^2 + p^3) time, O(p^2 + np) memory.

    Returns (theta, cov, resid, df) with shapes (p,), (p, p), (n,), int.
    """
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float).ravel()
    n, p = X.shape

    G = X.T @ X
    L = np.linalg.cholesky(G)

    # theta via Cholesky solves only
    theta = np.linalg.solve(L.T, np.linalg.solve(L, X.T @ y))
    resid = y - X @ theta

    # leverage (uses the Cholesky-built inverse)
    K = _chol_inverse(L)
    h = np.einsum('ij,jk,ik->i', X, K, X)
    h = np.clip(h, 0.0, 0.99)

    w = resid**2 / (1.0 - h)**2
    S = X.T @ (w[:, None] * X)
    cov = K @ S @ K
    cov = 0.5 * (cov + cov.T)

    return theta, cov, resid, n - p
