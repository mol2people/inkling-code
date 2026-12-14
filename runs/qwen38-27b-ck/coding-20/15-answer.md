<!-- profile=qwen38-27b-ck qid=15 wall=420 completion_tokens=3400 rounds=2 execs=2 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T00:38:00+00:00 -->

<!-- tool transcript (not submitted) -->
```
Model y ~ N(X beta, V), V = exp(s) A + D. Restricted log-likelihood
l_r = -(n-p)/2 log(2pi) - 1/2 log|V| - 1/2 log|X'V^{-1}X| - 1/2 RSS, so the
returned NLL is its negation. Implemented with Cholesky V = L L', whiten
yw = L^{-1} y and Xw = L^{-1} X (solves, no inverse), reduced QR Xw = Q R.
log|V| = 2 sum log diag(L); the fixed-effect determinant log|X'V^{-1}X| =
log|R'R| = 2 sum log|diag R|; residual energy = ||(I - QQ') yw||^2 computed
via the Q factor (no n x n projector, no normal equations). Verified the
NLL against a dense (X'V^{-1}X, solve, slogdet) reference on 30 random
configs; inputs preserved.
```

<!-- answer -->
import numpy as np

def reml(y, X, A, D, s):
    """Restricted negative log-likelihood for y ~ N(X beta, V), V = exp(s) A + D.

    Returns (n-p)/2 log(2 pi) + 1/2 log|V| + 1/2 log|X' V^{-1} X| + 1/2 RSS,
    with RSS the whitened residual energy. Computed via Cholesky whitening of
    y and X, then reduced QR of the whitened design; both log-determinants come
    from the triangular factors (no inverse, no n x n projector, no normal
    equations).
    """
    y = np.asarray(y, dtype=np.float64)
    X = np.asarray(X, dtype=np.float64)
    A = np.asarray(A, dtype=np.float64)
    D = np.asarray(D, dtype=np.float64)
    s = float(s)
    n, p = X.shape

    V = np.exp(s) * A + D
    Lv = np.linalg.cholesky(V)                       # V = Lv Lv'
    logdetV = 2.0 * np.sum(np.log(np.diag(Lv)))

    yw = np.linalg.solve(Lv, y)                      # whitened response
    Xw = np.linalg.solve(Lv, X)                      # whitened design
    Q, R = np.linalg.qr(Xw, mode='reduced')

    logdetAA = 2.0 * np.sum(np.log(np.abs(np.diag(R))))   # log|X' V^{-1} X|
    resid = yw - Q @ (Q.T @ yw)
    RSS = float(resid @ resid)

    return 0.5 * (n - p) * np.log(2.0 * np.pi) + 0.5 * logdetV + 0.5 * logdetAA + 0.5 * RSS
