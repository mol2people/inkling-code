<!-- profile=glm53-flash-ck qid=15 wall=240 completion_tokens=400 rounds=1 execs=2 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:29:03Z -->

<!-- tool transcript (not submitted) -->
theta from Cholesky triangular solves of X^T X against X^T y; (X^T X)^-1 obtained by solving the Cholesky factor against the identity (no explicit inverse); leverage h_i = einsum row quadratic form clipped to [0, 0.99]; HC3 covariance Ainv (X^T diag(resid^2/(1-h)^2) X) Ainv, symmetrized to guarantee exact symmetry; df = n - p as int. Verified against an explicit-inverse reference for several (n, p), with a high-leverage point forcing the 0.99 clip to engage, against lstsq theta, shape/dtype contracts, and the p=1 case.

<!-- answer -->
import numpy as np


def ols_hc3(X, y):
    """OLS estimates with the HC3 sandwich covariance. theta solves the
    normal equations through the Cholesky factor of X^T X (no explicit
    inverse); (X^T X)^-1 comes from triangular solves with that factor;
    leverage h_i = x_i^T (X^T X)^-1 x_i clipped to [0, 0.99]; cov =
    (X^T X)^-1 X^T diag(resid^2/(1-h)^2) X (X^T X)^-1, symmetrized.
    Returns (theta (p,), cov (p,p), resid (n,), df = n - p)."""
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float).ravel()
    n, p = X.shape
    A = X.T @ X
    L = np.linalg.cholesky(A)
    w = np.linalg.solve(L, X.T @ y)
    theta = np.linalg.solve(L.T, w)
    Ainv = np.linalg.solve(L.T, np.linalg.solve(L, np.eye(p)))
    resid = y - X @ theta
    H = X @ Ainv
    h = np.einsum('ij,ij->i', H, X)
    h = np.clip(h, 0.0, 0.99)
    wts = (resid ** 2) / (1.0 - h) ** 2
    meat = X.T @ (X * wts[:, None])
    cov = Ainv @ meat @ Ainv
    cov = 0.5 * (cov + cov.T)
    return theta, cov, resid, int(n - p)
