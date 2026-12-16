<!-- profile=gpt-oss-120b-ck qid=15 ts=2026-12-16T15:20:00 -->
<!-- answer -->
import numpy as np

def ols_hc3(X: np.ndarray, y: np.ndarray):
    """Ordinary least‑squares with HC3 sandwich covariance.
    Returns (theta, cov, resid, df).
    """
    X = np.asarray(X, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    n, p = X.shape
    # compute XtX and its Cholesky factor
    XtX = X.T @ X
    L = np.linalg.cholesky(XtX)
    # solve for theta using Cholesky solves
    rhs = X.T @ y
    theta = np.linalg.solve(L.T, np.linalg.solve(L, rhs))
    resid = y - X @ theta
    # compute leverages h_i = x_i^T (XtX)^{-1} x_i
    # (XtX)^{-1} = L^{-T} L^{-1}
    # solve L v = x_i^T^T => v = L^{-1} x_i^T
    v = np.linalg.solve(L, X.T)  # shape (p, n)
    h = np.sum(v ** 2, axis=0)
    h = np.clip(h, 0.0, 0.99)
    # HC3 weights
    w = resid / (1.0 - h)
    D = w ** 2
    # B = X.T @ diag(D) @ X
    B = X.T @ (D[:, None] * X)
    # compute (XtX)^{-1}
    inv_XtX = np.linalg.solve(L.T, np.linalg.solve(L, np.eye(p)))
    cov = inv_XtX @ B @ inv_XtX
    # ensure symmetry
    cov = (cov + cov.T) * 0.5
    df = n - p
    return theta, cov, resid, int(df)
