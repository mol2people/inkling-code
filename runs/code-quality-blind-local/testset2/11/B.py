import numpy as np


def _chol_lower(A):
    n = A.shape[0]
    L = np.zeros((n, n))
    for i in range(n):
        for j in range(i + 1):
            s = A[i, j] - np.sum(L[i, :j] * L[j, :j])
            if i == j:
                if not np.isfinite(s) or s <= 0.0:
                    return None
                L[i, i] = np.sqrt(s)
            else:
                L[i, j] = s / L[j, j]
    return L


def reml_subspace_nll(z, Q, dates, v1, phi1, v2, v0):
    """Log-normalizer term log(det(L)) + 0.5 * ||L^{-1} z||^2 for S = v1*Q^T K(phi1) Q + v2*Q^T K(phi2) Q + v0*I.
    Complexity O(n^2 * r) time (r <= 8, r = Q.shape[1]) and O(n * r) memory; no n x n matrix is formed.
    Return +inf if Cholesky factorization fails or the result is non-finite.
    """
    Q = np.asarray(Q, dtype=float)
    dates = np.asarray(dates, dtype=float)
    z = np.asarray(z, dtype=float).reshape(-1)
    n, r = Q.shape
    S = np.zeros((r, r))
    block = 128
    for (v, phi) in [(v1, phi1), (v2, phi2)]:
        if v == 0.0:
            continue
        W = np.zeros((n, r))
        for start in range(0, n, block):
            stop = min(start + block, n)
            d = dates[start:stop, None] - dates[None, :]
            K = np.power(phi, np.abs(d))
            W[start:stop] = K @ Q
        S = S + v * (Q.T @ W)
    S = S + v0 * np.eye(r)
    if not np.all(np.isfinite(S)):
        return np.inf
    L = _chol_lower(S)
    if L is None:
        return np.inf
    x = np.zeros(r)
    for i in range(r):
        s = z[i] - np.dot(L[i, :i], x[:i])
        x[i] = s / L[i, i]
    if not np.all(np.isfinite(x)):
        return np.inf
    logdet = np.sum(np.log(np.diag(L)))
    nll = logdet + 0.5 * np.dot(x, x)
    if not np.isfinite(nll):
        return np.inf
    return float(nll)
