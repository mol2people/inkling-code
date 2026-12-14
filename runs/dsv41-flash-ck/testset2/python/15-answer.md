<!-- profile=dsv41-flash-ck qid=15 wall=190 completion_tokens=290 rounds=2 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:29:05Z -->

<!-- tool transcript (not submitted) -->
```
Read prompt. Computed theta by lstsq, resid = y - X theta, Cholesky L of X^T X, solved
A = L^{-1} X^T and B = L^{-T} A = (X^T X)^{-1} X^T, leverage h = sum(A^2, axis=0) clipped to
[0, 0.99], weights residual^2/(1-h)^2, and cov = (B * w) @ B^T symmetrized, df = n-p int.
Verified against explicit inverse sandwich reference (cov error ~1e-17), symmetry,
shapes/dtypes, leverage clipping case, and input preservation.
```

<!-- answer -->
import numpy as np


def ols_hc3(X, y):
    """OLS estimate with HC3 sandwich covariance using Cholesky factors of X^T X.

    Complexity: O(n p^2 + p^3) time and O(n p + n) memory; inputs are preserved.
    Returns theta (p,), symmetric cov (p, p), resid (n,), and integer df = n - p.
    """
    X = np.asarray(X, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    n, p = X.shape
    theta = np.linalg.lstsq(X, y, rcond=None)[0]
    resid = y - X @ theta
    L = np.linalg.cholesky(X.T @ X)
    A = np.linalg.solve(L, X.T)        # L^{-1} X^T, p by n
    B = np.linalg.solve(L.T, A)        # (X^T X)^{-1} X^T, p by n
    h = np.clip(np.sum(A * A, axis=0), 0.0, 0.99)
    w = (resid / (1.0 - h)) ** 2
    cov = (B * w[None, :]) @ B.T
    cov = 0.5 * (cov + cov.T)
    return theta, cov, resid, int(n - p)
