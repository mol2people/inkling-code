<!-- profile=minimax-m31-flash-ck qid=11 ts=2026-12-16T00:52:49+01:00 -->
<!-- answer -->
import numpy as np


def _qtKq(Q, dates, phi):
    """Return Q^T K(phi) Q for K(phi)[i, j] = phi ** |dates[i] - dates[j]|.

    The past and future halves of the kernel sum are accumulated with two
    decaying recursions, so only O(n r) work and memory are needed and no
    n-by-n matrix is ever formed.
    """
    n, r = Q.shape
    if n == 0:
        return np.zeros((r, r))

    d = dates.astype(np.float64)
    log_phi = np.log(phi)
    gaps = np.diff(d)

    # future contribution: G_i = sum_{j>i} Q[j] phi^(dates[j]-dates[i])
    G = np.zeros((n, r))
    acc = np.zeros(r)
    for i in range(n - 1, 0, -1):
        acc = np.exp(gaps[i - 1] * log_phi) * (acc + Q[i])
        G[i - 1] = acc

    # past contribution: P_i = sum_{j<i} Q[j] phi^(dates[i]-dates[j])
    M = np.zeros((r, r))
    past = np.zeros(r)
    for i in range(n):
        if i > 0:
            past = np.exp(gaps[i - 1] * log_phi) * (past + Q[i - 1])
        u = past + G[i] + Q[i]
        M += np.outer(Q[i], u)
    return M


def reml_subspace_nll(z, Q, dates, v1, phi1, v2, phi2, v0):
    """Restricted negative log likelihood in a low-rank kernel subspace.

    With S = v1 Q^T K(phi1) Q + v2 Q^T K(phi2) Q + v0 I and L the lower
    Cholesky factor of S, the value returned is log(det L) + 0.5 ||L^{-1} z||^2
    (equivalently -0.5 log det S - 0.5 z^T S^{-1} z); +inf is returned when
    the factorisation fails or the result is not finite.

    The kernel embeddings are accumulated by decaying recursions, so the
    memory stays linear in n (O(n r)) and no n-by-n matrix is formed; the
    cost is O(n r^2 + r^3).
    """
    z = np.asarray(z, dtype=np.float64).ravel()
    Q = np.asarray(Q, dtype=np.float64)
    dates = np.asarray(dates)

    r = Q.shape[1]
    try:
        M1 = _qtKq(Q, dates, float(phi1))
        M2 = _qtKq(Q, dates, float(phi2))
        S = float(v1) * M1 + float(v2) * M2 + float(v0) * np.eye(r)
        S = 0.5 * (S + S.T)
        L = np.linalg.cholesky(S)
        logdet_half = float(np.sum(np.log(np.diag(L))))
        w = np.linalg.solve(L, z)
        val = logdet_half + 0.5 * float(w @ w)
    except (np.linalg.LinAlgError, ValueError, FloatingPointError):
        return np.inf
    if not np.isfinite(val):
        return np.inf
    return float(val)
