import numpy as np


def ols_hc3(X, y):
    """OLS with HC3 (robust) covariance.

    Returns (theta, cov, resid, df):
      theta : least-squares coefficients, shape (p,)
      cov   : HC3 sandwich covariance, shape (p, p), symmetric
      resid : y - X @ theta, shape (n,)
      df    : n - p (int)

    Numerics: X^T X is factored with a Cholesky decomposition and all solves use
    triangular substitution, avoiding an explicit matrix inverse; float64 is used
    throughout and cov is symmetrized at the end.
    """
    X = np.asarray(X, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    n, p = X.shape

    # Cholesky factor of the normal equations matrix X^T X.
    L = np.linalg.cholesky(X.T @ X)  # lower triangular

    # Forward substitution: solve L U = B.
    def forward(B):
        U = np.empty((p, B.shape[1]), dtype=np.float64)
        for i in range(p):
            U[i] = (B[i] - L[i, :i] @ U[:i]) / L[i, i]
        return U

    # Back substitution: solve L^T U = B.
    def back(B):
        U = np.empty((p, B.shape[1]), dtype=np.float64)
        for i in range(p - 1, -1, -1):
            U[i] = (B[i] - L[i + 1:, i] @ U[i + 1:]) / L[i, i]
        return U

    # theta = (X^T X)^-1 X^T y via the Cholesky factor.
    theta = back(forward((X.T @ y)[:, None])).ravel()
    resid = y - X @ theta

    # Leverage h_i = x_i^T (X^T X)^-1 x_i = ||L^-1 x_i||^2, clipped to [0, 0.99].
    M = forward(X.T)  # L^-1 X^T, shape (p, n)
    h = np.clip(np.sum(M * M, axis=0), 0.0, 0.99)

    # (X^T X)^-1 = L^{-T} L^{-1} from the Cholesky factor (no explicit inverse).
    T = forward(np.eye(p))       # L^{-1}
    Ainv = T.T @ T               # (X^T X)^{-1}
    B = X @ Ainv                 # rows: x_i^T (X^T X)^-1

    # HC3 sandwich covariance.
    w = (resid * resid) / ((1.0 - h) ** 2)
    cov = B.T @ (w[:, None] * B)
    cov = 0.5 * (cov + cov.T)    # enforce symmetry

    return theta, cov, resid, int(n - p)
