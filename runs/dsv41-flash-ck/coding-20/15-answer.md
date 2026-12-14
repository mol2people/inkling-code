<!-- profile=dsv41-flash-ck qid=15 wall=155 completion_tokens=190 rounds=2 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:32:03Z -->

<!-- tool transcript (not submitted) -->
```
Read prompt. Formed V = exp(s)*A + D, Cholesky L, whitened y and X by solving with L,
reduced QR of whitened X for Q,R. log|V| = 2 sum log diag(L), log|X'V^-1 X| = 2 sum log|diag(R)|,
residual energy = ||yw - Q(Q'yw)||^2. Verified against dense slogdet/inverse formula for
several s (exact agreement) and input preservation.
```

<!-- answer -->
import numpy as np


def reml(y, X, A, D, s):
    """Restricted negative log likelihood for V = exp(s) * A + D.

    Complexity: O(n^3 + n^2 p + n p^2) time and O(n^2) memory for the Cholesky
    whitening and reduced QR factors, with no explicit inverse or normal equations.
    Double precision is used and inputs are preserved.
    """
    y = np.asarray(y, dtype=np.float64)
    X = np.asarray(X, dtype=np.float64)
    A = np.asarray(A, dtype=np.float64)
    D = np.asarray(D, dtype=np.float64)
    V = np.exp(float(s)) * A + D
    L = np.linalg.cholesky(V)
    n, p = X.shape
    yw = np.linalg.solve(L, y)
    Xw = np.linalg.solve(L, X)
    Q, R = np.linalg.qr(Xw, mode="reduced")
    logdetV = 2.0 * np.sum(np.log(np.diag(L)))
    logdetXtVX = 2.0 * np.sum(np.log(np.abs(np.diag(R))))
    rw = yw - Q @ (Q.T @ yw)
    rss = float(rw @ rw)
    return 0.5 * (
        logdetV + logdetXtVX + (n - p) * np.log(2.0 * np.pi) + rss
    )
