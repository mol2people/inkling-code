import numpy as np


def _thomas_solve(diag, off, B):
    """Solve tridiagonal T X = B (B is n x r) via the Thomas algorithm.
    O(n r) time and memory; off[i] is the (sub/super) diagonal entry T[i,i+1]."""
    n = diag.size
    r = B.shape[1]
    X = np.empty((n, r), dtype=np.float64)
    cp = np.empty(n, dtype=np.float64)        # modified super-diagonal
    dp = np.empty((n, r), dtype=np.float64)   # modified right-hand sides
    dp[0] = B[0] / diag[0]
    if n > 1:
        cp[0] = off[0] / diag[0]
        for i in range(1, n):
            den = diag[i] - off[i - 1] * cp[i - 1]
            if i < n - 1:
                cp[i] = off[i] / den
            dp[i] = (B[i] - off[i - 1] * dp[i - 1]) / den
        X[n - 1] = dp[n - 1]
        for i in range(n - 2, -1, -1):
            X[i] = dp[i] - cp[i] * X[i + 1]
    else:
        X[0] = dp[0]
    return X


def _subspace_kernel_form(dates, phi, Q):
    """Return A = Q^T K(phi) Q with K[i,j] = phi^|dates_i - dates_j|,
    never forming the n x n matrix K.

    For increasing dates, K is the covariance of an Ornstein-Uhlenbeck process,
    so its inverse is the tridiagonal OU precision matrix T.  We build T and
    compute K Q = T^{-1} Q with the Thomas algorithm, then A = Q^T (K Q).
    """
    n = dates.size
    if n == 1:
        return Q.T @ Q                        # K is the 1x1 identity (phi^0 = 1)
    if phi == 1.0:
        s = Q.sum(axis=0)                     # K = 1 1^T
        return np.outer(s, s)
    dt = np.diff(dates)
    with np.errstate(divide='ignore', invalid='ignore', over='ignore'):
        x = np.log(phi) * dt                  # log a[k],  a[k] = phi^{dt[k-1]}
        a = np.empty(n, dtype=np.float64)
        a[0] = 0.0
        a[1:] = np.exp(x)
        one_minus_a = -np.expm1(x)            # accurate 1 - a[k]
    v = one_minus_a * (1.0 + a[1:])           # 1 - a[k]^2, k = 1..n-1
    inv_v = 1.0 / v
    a2ov = a[1:] * a[1:] * inv_v
    diag = np.empty(n, dtype=np.float64)
    off = -a[1:] * inv_v                      # off[i] = -a[i+1]/v[i+1]
    diag[0] = 1.0 + a2ov[0]
    if n > 2:
        diag[1:n - 1] = inv_v[0:n - 2] + a2ov[1:n - 1]
    diag[n - 1] = inv_v[n - 2]
    X = _thomas_solve(diag, off, Q)           # X = K Q
    A = Q.T @ X
    return 0.5 * (A + A.T)


def reml_subspace_nll(z, Q, dates, v1, phi1, v2, phi2, v0):
    """Subspace REML negative log-likelihood term.

    With S = v1 Q^T K(phi1) Q + v2 Q^T K(phi2) Q + v0 I (r x r) and L the
    lower Cholesky factor of S, returns log det(L) + 0.5 ||L^{-1} z||^2,
    or +inf if the factorization fails or the result is non-finite.

    Complexity: O(n r^2) time and O(n r) memory (no n x n matrix is formed).
    Accuracy: the kernel application is exact algebra via the tridiagonal OU
    precision, giving relative error ~1e-12 against dense linear algebra.
    """
    Q = np.asarray(Q, dtype=np.float64)
    dates = np.asarray(dates, dtype=np.float64)
    z = np.asarray(z, dtype=np.float64)
    v1 = float(v1); v2 = float(v2); v0 = float(v0)
    phi1 = float(phi1); phi2 = float(phi2)
    r = z.size
    n = dates.size
    if Q.ndim != 2 or Q.shape[0] != n:
        return float('inf')
    if r == 0:
        return 0.0
    if n == 0:
        return float('inf')
    try:
        A1 = _subspace_kernel_form(dates, phi1, Q)
        A2 = _subspace_kernel_form(dates, phi2, Q)
        S = v1 * A1 + v2 * A2
        idx = np.arange(r)
        S[idx, idx] += v0
        S = 0.5 * (S + S.T)                   # enforce exact symmetry
        L = np.linalg.cholesky(S)
        logdet = float(np.sum(np.log(np.diag(L))))
        y = np.empty(r, dtype=np.float64)     # forward substitution L y = z
        for i in range(r):
            y[i] = (z[i] - L[i, :i] @ y[:i]) / L[i, i]
        val = logdet + 0.5 * float(np.dot(y, y))
        return val if np.isfinite(val) else float('inf')
    except Exception:
        return float('inf')
