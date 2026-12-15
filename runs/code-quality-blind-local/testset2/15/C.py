import numpy as np


def ols_hc3(X, y):
    """HC3 robust covariance for OLS.

    Returns (theta, cov, resid, df):
      theta : (p,) OLS estimates
      cov   : (p,p) HC3 covariance (symmetrized)
      resid : (n,) residuals y - X theta
      df    : int, n - p
    (X^T X)^-1 is applied via Cholesky triangular solves, never formed explicitly.
    """
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float).ravel()
    n, p = X.shape

    XtX = X.T @ X
    L = np.linalg.cholesky(XtX)

    def ch_solve(b):
        # solve (X^T X) z = b via L L^T: L L^T z = b
        z = np.linalg.solve(L, b)
        return np.linalg.solve(L.T, z)

    theta = ch_solve(X.T @ y)
    resid = y - X @ theta

    A = ch_solve(X.T)                    # (X^T X)^-1 X^T, shape (p, n)
    h = np.sum(A * X.T, axis=0)
    h = np.clip(h, 0.0, 0.99)

    w = resid**2 / (1.0 - h)**2
    cov = (A * w[None, :]) @ A.T         # (XtX)^-1 X' diag(w) X (XtX)^-1
    cov = (cov + cov.T) / 2.0

    df = int(n - p)
    return theta, cov, resid, df
