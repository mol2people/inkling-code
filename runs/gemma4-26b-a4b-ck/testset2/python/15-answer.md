<!-- profile=gemma4-26b-a4b-ck qid=15 ts=2026-12-16T00:50:14+0100 -->
<!-- answer -->
import numpy as np


def ols_hc3(X, y):
    """Fit OLS and compute the HC3 sandwich covariance using a Cholesky factorization of X^T X.
    Time and memory are O(n p^2 + p^3), dominated by least-squares fit and sandwich products.
    Inputs are not modified; the returned covariance is symmetrized and leverages are clipped to [0, 0.99].
    """
    X_arr = np.asarray(X, dtype=np.float64)
    y_arr = np.asarray(y, dtype=np.float64)
    n, p = X_arr.shape
    XtX = X_arr.T @ X_arr
    L = np.linalg.cholesky(XtX)
    Xty = X_arr.T @ y_arr
    theta = np.linalg.solve(L.T, np.linalg.solve(L, Xty))
    Linv = np.linalg.solve(L, np.eye(p, dtype=np.float64))
    inv_XtX = Linv.T @ Linv
    resid = y_arr - X_arr @ theta
    h = np.sum((X_arr @ inv_XtX) * X_arr, axis=1)
    h = np.clip(h, 0.0, 0.99)
    scale = resid * resid / ((1.0 - h) ** 2)
    meat = X_arr.T @ (scale[:, None] * X_arr)
    cov = inv_XtX @ meat @ inv_XtX
    cov = 0.5 * (cov + cov.T)
    df = int(n - p)
    return theta, cov, resid, df
