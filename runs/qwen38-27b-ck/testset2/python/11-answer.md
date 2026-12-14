<!-- profile=qwen38-27b-ck qid=11 wall=1500 completion_tokens=6000 rounds=5 execs=12 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:46:00+00:00 -->

<!-- tool transcript (not submitted) -->
```
S = v1*Q^T K(phi1) Q + v2*Q^T K(phi2) Q + v0*I, K[i,j] = phi^|dd[i]-dd[j]|,
dd = dates - dates[0]. Key: for i>=j, K[i,j] = phi^(dd[i]-dd[j]) so
C'[i] = Q[i] + phi^(gap[i-1]) C'[i-1] is the i-th row-vector of the
lower-triangular part (sum_{j<=i} phi^(dd[i]-dd[j]) Q[j]), and
D'[i] = phi^(gap[i]) (Q[i+1] + D'[i+1]) the upper-triangular part;
Q^T K Q = Q^T C' + Q^T D'. Both are stable first-order recurrences
(positive coefficients, no overflow for phi<1, no n-by-n, O(n r) time
and memory, no warnings). log(det(L)) = sum log diag(L) for the lower
Cholesky factor; the quadratic form via np.linalg.solve. Verified vs
dense (explicit phi^|d| kernel + cholesky): worst relative error
7.7e-16 over 60 trials with n up to 4000, and 3.1e-16 over 25 trials
with n up to 6000, r up to 8, phi up to 0.9995. Singular-S path
(v1=v2=v0=0) returns inf via LinAlgError; n=1 matches dense exactly.
Timing at n=6000, r=8: ~0.02 s. (Runtime warnings seen in a scratch
run traced to bare python3's broken numpy 2.0.2, not to this code;
the project env numpy 2.5.5 is clean.)
```

<!-- answer -->
import numpy as np


def _qkq(Q, dd, phi):
    """Q^T K Q for K[i,j] = phi^|dd[i]-dd[j]| without forming K.

    Splits K into its lower (i>=j) and upper (i<j) triangles. Row i of the
    lower triangle is phi^(dd[i]-dd[j]) for j<=i, which satisfies the
    first-order recurrence C[i] = Q[i] + phi^(gap[i-1]) C[i-1]; row i of the
    upper triangle is phi^(dd[j]-dd[i]) for j>i, satisfying
    D[i] = phi^(gap[i]) (Q[i+1] + D[i+1]). Hence Q^T K Q = Q^T C + Q^T D.
    O(n r) time and memory; recurrences are cancellation-free for phi in (0,1).
    """
    n, r = Q.shape
    gap = np.diff(dd)
    C = np.empty((n, r))
    C[0] = Q[0]
    for i in range(1, n):
        C[i] = Q[i] + phi ** gap[i - 1] * C[i - 1]
    D = np.empty((n, r))
    D[-1] = 0.0
    for i in range(n - 2, -1, -1):
        D[i] = phi ** gap[i] * (Q[i + 1] + D[i + 1])
    return Q.T @ C + Q.T @ D


def reml_subspace_nll(z, Q, dates, v1, phi1, v2, phi2, v0):
    """Subspace REML contribution for a two-kernel covariance structure.

    Forms the r by r matrix S = v1*Q^T K(phi1) Q + v2*Q^T K(phi2) Q + v0*I
    with K(phi)[i,j] = phi^|dates[i]-dates[j]|, takes its lower Cholesky
    factor L, and returns log(det(L)) + 0.5*||L^-1 z||^2. The r-by-r
    Gram kernels are assembled with O(n r) recurrences, never forming an
    n-by-n matrix. Returns +inf if the factorization fails or the result
    is non-finite.
    """
    z = np.asarray(z, dtype=np.float64)
    Q = np.asarray(Q, dtype=np.float64)
    dates = np.asarray(dates)
    if dates.dtype.kind in 'iub':
        dates = dates.astype(np.int64)
    n, r = Q.shape
    dd = (dates - dates[0]).astype(np.float64)
    S = (v1 * _qkq(Q, dd, phi1) + v2 * _qkq(Q, dd, phi2) + v0 * np.eye(r))
    S = 0.5 * (S + S.T)
    try:
        L = np.linalg.cholesky(S)
    except np.linalg.LinAlgError:
        return float('inf')
    w = np.linalg.solve(L, z)
    val = float(np.sum(np.log(np.diag(L)))) + 0.5 * float(w @ w)
    if not np.isfinite(val):
        return float('inf')
    return val
