<!-- profile=llama33-70b-ck qid=15 ts=2026-12-16T00:30:14+0100 -->
<!-- answer -->
import numpy as np


def ols_hc3(X, y):
    X = np.asarray(X, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    n, p = X.shape
    XtX = X.T @ X
    L = np.linalg.cholesky(XtX)
    Xty = X.T @ y
    tmp = np.linalg.solve(L, Xty)
    theta = np.linalg.solve(L.T, tmp)
    resid = y - X @ theta
    eye = np.eye(p, dtype=np.float64)
    Ginv = np.linalg.solve(L.T, np.linalg.solve(L, eye))
    Ginv = 0.5 * (Ginv + Ginv.T)
    h = np.einsum("ij,jk,ik->i", X, Ginv, X)
    h = np.clip(h, 0.0, 0.99)
    w = (resid * resid) / ((1.0 - h) ** 2)
    B = X @ Ginv
    cov = B.T @ (w[:, None] * B)
    cov = 0.5 * (cov + cov.T)
    return theta, cov, resid, int(n - p)
