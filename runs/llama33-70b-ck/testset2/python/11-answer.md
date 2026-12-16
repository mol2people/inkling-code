<!-- profile=llama33-70b-ck qid=11 ts=2026-12-16T00:30:14+0100 -->
<!-- answer -->
import numpy as np


def reml_subspace_nll(z, Q, dates, v1, phi1, v2, phi2, v0):
    Q = np.asarray(Q, dtype=np.float64)
    dates = np.asarray(dates, dtype=np.float64)
    z = np.asarray(z, dtype=np.float64)
    n, r = Q.shape

    def projected_kernel(phi):
        phi = float(phi)
        left = np.empty((n, r), dtype=np.float64)
        acc = Q[0].copy()
        left[0] = acc
        for i in range(1, n):
            gap = dates[i] - dates[i - 1]
            acc = Q[i] + (phi ** gap) * acc
            left[i] = acc
        U = left
        acc = Q[n - 1].copy()
        U[n - 1] += acc - Q[n - 1]
        for i in range(n - 2, -1, -1):
            gap = dates[i + 1] - dates[i]
            acc = Q[i] + (phi ** gap) * acc
            U[i] += acc - Q[i]
        return Q.T @ U

    S = v1 * projected_kernel(phi1) + v2 * projected_kernel(phi2)
    S = S + float(v0) * np.eye(r)
    S = 0.5 * (S + S.T)
    try:
        L = np.linalg.cholesky(S)
    except np.linalg.LinAlgError:
        return float("inf")
    diag = np.diag(L)
    if np.any(diag <= 0.0) or not np.all(np.isfinite(L)):
        return float("inf")
    logdet = float(np.sum(np.log(diag)))
    try:
        w = np.linalg.solve(L, z)
    except np.linalg.LinAlgError:
        return float("inf")
    quad = 0.5 * float(np.dot(w, w))
    val = logdet + quad
    if not np.isfinite(val):
        return float("inf")
    return float(val)
