import numpy as np


def reml_subspace_nll(z, Q, dates, v1, phi1, v2, phi2, v0):
    """log det L + 0.5 ||L^-1 z||^2 with L the lower Cholesky factor of
    S = v1 Q^T K(phi1) Q + v2 Q^T K(phi2) Q + v0 I, K(phi)[i,j] =
    phi^|dates[i]-dates[j]|. The quadratic forms are accumulated in row
    blocks of the kernel, so memory is linear in n (no n by n matrix);
    returns +inf if the factorization fails or the value is non-finite."""
    Q = np.asarray(Q, dtype=float)
    d = np.asarray(dates, dtype=float).ravel()
    zz = np.asarray(z, dtype=float).ravel()
    n, r = Q.shape

    def qtKQ(phi):
        M = np.zeros((r, r))
        block = 512
        for a in range(0, n, block):
            b = min(a + block, n)
            D = np.abs(d[a:b, None] - d[None, :])
            W = np.power(phi, D)
            KQ = W @ Q                      # (b-a, r)
            M += Q[a:b].T @ KQ
        return M

    S = v1 * qtKQ(phi1) + v2 * qtKQ(phi2) + v0 * np.eye(r)
    S = 0.5 * (S + S.T)
    try:
        L = np.linalg.cholesky(S)
    except np.linalg.LinAlgError:
        return np.inf
    w = np.linalg.solve(L, zz)
    val = float(np.log(np.diag(L)).sum() + 0.5 * (w @ w))
    if not np.isfinite(val):
        return np.inf
    return val