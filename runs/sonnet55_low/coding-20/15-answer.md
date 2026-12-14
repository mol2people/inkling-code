<!-- profile=sonnet55_low qid=15 wall=10 completion_tokens=450 rounds=1 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:36:31Z -->

<!-- tool transcript (not submitted) -->
V=exp(s)A+D, Cholesky whiten y and X by triangular-type solves, reduced QR of whitened X, rss from y - Q(Q^T y), logdet V=2 sum log diag(Lc), logdet(X'V^-1X)=2 sum log|diag R|. nll=0.5[(n-p)log2pi+...]. Verified at 3 values of s against mpmath 40-digit explicit-inverse formula: agreement <=2e-15.

<!-- answer -->
import numpy as np

def reml(y, X, A, D, s):
    y = np.asarray(y, dtype=float)
    X = np.asarray(X, dtype=float)
    n, p = X.shape
    V = np.exp(s) * np.asarray(A, dtype=float) + np.asarray(D, dtype=float)
    V = 0.5 * (V + V.T)
    Lc = np.linalg.cholesky(V)
    yw = np.linalg.solve(Lc, y)
    Xw = np.linalg.solve(Lc, X)
    Qx, Rx = np.linalg.qr(Xw, mode='reduced')
    res = yw - Qx @ (Qx.T @ yw)
    rss = res @ res
    logdet_V = 2.0 * np.sum(np.log(np.diag(Lc)))
    logdet_X = 2.0 * np.sum(np.log(np.abs(np.diag(Rx))))
    return 0.5 * ((n - p) * np.log(2.0 * np.pi) + logdet_V + logdet_X + rss)
