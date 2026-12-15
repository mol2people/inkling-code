<!-- profile=gpt-6-luna-low-ck qid=11 ts=2026-12-15T13:31:42+01:00 -->
<!-- answer -->
import numpy as np

def reml_subspace_nll(z, Q, dates, v1, phi1, v2, phi2, v0):
    z = np.asarray(z, dtype=np.float64)
    Q = np.asarray(Q, dtype=np.float64)
    dates = np.asarray(dates)
    n, r = Q.shape
    S = float(v0) * np.eye(r, dtype=np.float64)
    gaps = np.diff(dates).astype(np.float64)
    for variance, phi in ((v1, phi1), (v2, phi2)):
        if variance == 0:
            continue
        phi = float(phi)
        if phi == 0.0:
            a = np.zeros(n - 1, dtype=np.float64)
        else:
            a = np.exp(gaps * np.log(phi))
        left = np.empty_like(Q)
        right = np.empty_like(Q)
        left[0] = Q[0]
        for i in range(1, n):
            left[i] = Q[i] + a[i - 1] * left[i - 1]
        right[-1] = Q[-1]
        for i in range(n - 2, -1, -1):
            right[i] = Q[i] + a[i] * right[i + 1]
        KQ = left + right - Q
        S += float(variance) * (Q.T @ KQ)
    try:
        L = np.linalg.cholesky(S)
        whitened = np.linalg.solve(L, z)
        value = np.sum(np.log(np.diag(L))) + 0.5 * (whitened @ whitened)
        return float(value) if np.isfinite(value) else np.inf
    except np.linalg.LinAlgError:
        return np.inf
