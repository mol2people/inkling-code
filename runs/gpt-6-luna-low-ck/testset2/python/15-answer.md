<!-- profile=gpt-6-luna-low-ck qid=15 ts=2026-12-15T13:31:42+01:00 -->
<!-- answer -->
import numpy as np

def ols_hc3(X, y):
    X = np.asarray(X, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    theta = np.linalg.lstsq(X, y, rcond=None)[0]
    resid = y - X @ theta
    xtx = X.T @ X
    C = np.linalg.cholesky(xtx)
    identity = np.eye(X.shape[1], dtype=np.float64)
    inv_xtx = np.linalg.solve(C.T, np.linalg.solve(C, identity))
    h = np.einsum('ij,jk,ik->i', X, inv_xtx, X)
    h = np.clip(h, 0.0, 0.99)
    weights = (resid / (1.0 - h)) ** 2
    meat = X.T @ (weights[:, None] * X)
    cov = inv_xtx @ meat @ inv_xtx
    cov = 0.5 * (cov + cov.T)
    return theta, cov, resid, int(X.shape[0] - X.shape[1])
