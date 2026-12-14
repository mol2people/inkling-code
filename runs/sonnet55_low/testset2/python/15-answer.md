<!-- profile=sonnet55_low qid=15 wall=10 completion_tokens=500 rounds=1 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:41:33Z -->

<!-- tool transcript (not submitted) -->
theta by lstsq; Cholesky X'X=LL'; W=L^-1 X' gives leverage h=colsum(W^2) (clipped to [0,.99]) and M=L^-T W=(X'X)^-1 X'; cov=(M*w)M' with w=(resid/(1-h))^2, symmetrised. Matches explicit-inverse formula (rel diff 5e-16), shapes (p,),(p,p),(n,), int df, high-leverage point finite, input unchanged.

<!-- answer -->
import numpy as np

def ols_hc3(X, y):
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    n, p = X.shape
    theta = np.linalg.lstsq(X, y, rcond=None)[0]
    resid = y - X @ theta
    L = np.linalg.cholesky(X.T @ X)               # X'X = L L'
    W = np.linalg.solve(L, X.T)                   # L^-1 X'  (p, n)
    h = np.clip(np.einsum('ij,ij->j', W, W), 0.0, 0.99)
    M = np.linalg.solve(L.T, W)                   # (X'X)^-1 X'
    w = (resid / (1.0 - h)) ** 2
    cov = (M * w) @ M.T
    cov = 0.5 * (cov + cov.T)
    return theta, cov, resid, int(n - p)
