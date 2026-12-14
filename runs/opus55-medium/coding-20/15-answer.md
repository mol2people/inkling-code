<!-- profile=opus55-medium qid=15 wall=19 completion_tokens=1500 rounds=4 execs=2 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:45:03Z -->

<!-- tool transcript (not submitted) -->
V = exp(s)A + D, C = chol(V); whiten [y X] via solve(C, .); reduced QR of whitened X; residual e = yt - Q(Q^T yt) (direct, not difference of squares); logdetV = 2 sum log diag C, log|X^T V^-1 X| = 2 sum log|diag R|; nll = 0.5((n-p)log 2pi + logdetV + logdetXVX + e^T e). Tested against 50-digit mpmath explicit-inverse REML (agree to 1 ulp), column-vector y, input preservation, warnings-as-errors.

<!-- answer -->
import numpy as np

def reml(y, X, A, D, s):
    y = np.asarray(y, dtype=float).reshape(-1)
    X = np.asarray(X, dtype=float)
    A = np.asarray(A, dtype=float)
    D = np.asarray(D, dtype=float)
    n, p = X.shape
    C = np.linalg.cholesky(np.exp(s) * A + D)
    W = np.linalg.solve(C, np.column_stack([y, X]))
    yt, Xt = W[:, 0], W[:, 1:]
    Q, R = np.linalg.qr(Xt, mode='reduced')
    e = yt - Q @ (Q.T @ yt)
    rss = e @ e
    logdetV = 2.0 * np.sum(np.log(np.diag(C)))
    logdetXVX = 2.0 * np.sum(np.log(np.abs(np.diag(R))))
    return float(0.5 * ((n - p) * np.log(2.0 * np.pi) + logdetV + logdetXVX + rss))
