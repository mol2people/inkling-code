<!-- profile=dsv41-flash-ck qid=11 wall=295 completion_tokens=400 rounds=2 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:28:11Z -->

<!-- tool transcript (not submitted) -->
```
Read prompt. Computed K(phi) Q row-wise in O(n r) with forward/backward scans
a_i = Q_i + phi^(t_i-t_{i-1}) a_{i-1}, b_i = Q_i + phi^(t_{i+1}-t_i) b_{i+1},
(KQ)_i = a_i + b_i - Q_i, using log1p for phi near 1. Formed r x r S with Q^T (KQ),
added v0 I, symmetrized, Cholesky-factored, and returned log|det L| + 0.5||L^-1 z||^2
or +inf on failure/non-finite. Verified against dense K1,K2 for n=5/40/300 and phi near 1
(rel err ~1e-16), failure -> inf, n=6000 timing (20 ms), memory linear, input preservation.
```

<!-- answer -->
import numpy as np


def _k_times_q(Q, dates, phi):
    """Compute K(phi) @ Q where K[i,j] = phi^|dates[i] - dates[j]|, in O(n r)."""
    n, r = Q.shape
    if n == 0:
        return np.zeros_like(Q)
    if n > 1:
        gaps = np.diff(dates)
        if phi > 0.0:
            z = gaps * np.log1p(phi - 1.0)
            q = np.exp(z)
        else:
            q = np.zeros(n - 1, dtype=np.float64)
    else:
        q = np.zeros(0, dtype=np.float64)
    a = np.empty_like(Q)
    a[0] = Q[0]
    for i in range(1, n):
        a[i] = Q[i] + q[i - 1] * a[i - 1]
    b = np.empty_like(Q)
    b[-1] = Q[-1]
    for i in range(n - 2, -1, -1):
        b[i] = Q[i] + q[i] * b[i + 1]
    return a + b - Q


def reml_subspace_nll(z, Q, dates, v1, phi1, v2, phi2, v0):
    """REML negative log likelihood in the subspace spanned by Q.

    Complexity: O(n r^2) time and O(n r + r^2) memory (linear in n); no n by n matrix
    is formed. Returns +inf on factorization failure or a non-finite result.
    """
    z = np.asarray(z, dtype=np.float64)
    Q = np.asarray(Q, dtype=np.float64)
    dates = np.asarray(dates, dtype=np.float64)
    n, r = Q.shape
    if r == 0:
        return 0.0
    KQ1 = _k_times_q(Q, dates, float(phi1))
    KQ2 = _k_times_q(Q, dates, float(phi2))
    S = float(v1) * (Q.T @ KQ1) + float(v2) * (Q.T @ KQ2)
    S = S + float(v0) * np.eye(r, dtype=np.float64)
    S = 0.5 * (S + S.T)
    try:
        L = np.linalg.cholesky(S)
    except np.linalg.LinAlgError:
        return np.inf
    logdet = float(np.sum(np.log(np.diag(L))))
    w = np.linalg.solve(L, z)
    val = logdet + 0.5 * float(w @ w)
    if not np.isfinite(val):
        return np.inf
    return val
