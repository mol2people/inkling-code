<!-- profile=minimax-m31-flash-ck qid=15 ts=2026-12-16T00:52:49+01:00 -->
<!-- answer -->
import numpy as np


def ols_hc3(X, y):
    """OLS fit with the HC3 heteroskedasticity-robust covariance.

    Returns (theta, cov, resid, df) where theta solves the least squares
    problem, resid = y - X theta, the leverage h_i is clipped to [0, 0.99] and
    cov = (X^T X)^{-1} X^T diag(resid_i^2 / (1-h_i)^2) X (X^T X)^{-1}; the
    number of degrees of freedom is n - p.

    The Cholesky factor C of X^T X = C C^T supplies the inverse action
    through triangular solves, so no explicit inverse is formed; the
    covariance is built as A A^T with A = C^{-T} C^{-1} X^T diag(sqrt(omega)),
    which is symmetric by construction.  Cost is O(n p^2 + p^3).
    """
    X = np.asarray(X, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64).ravel()
    n, p = X.shape

    xtx = X.T @ X
    C = np.linalg.cholesky(xtx)

    rhs = X.T @ y
    z = np.linalg.solve(C, rhs)
    theta = np.linalg.solve(C.T, z)

    resid = y - X @ theta

    Xw = np.linalg.solve(C, X.T)              # C^{-1} X^T
    h = np.einsum('pn,pn->n', Xw, Xw)
    h = np.clip(h, 0.0, 0.99)

    omega = (resid / (1.0 - h)) ** 2
    W = X * np.sqrt(omega)[:, None]           # n x p
    B = np.linalg.solve(C, W.T)               # C^{-1} W^T
    A = np.linalg.solve(C.T, B)               # C^{-T} C^{-1} W^T
    cov = A @ A.T
    cov = 0.5 * (cov + cov.T)

    return theta, cov, resid, int(n - p)
