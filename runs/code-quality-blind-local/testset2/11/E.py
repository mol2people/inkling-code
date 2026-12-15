import numpy as np


def reml_subspace_nll(z, Q, dates, v1, phi1, v2, phi2, v0):
    Q = np.asarray(Q, dtype=np.float64)
    dates = np.asarray(dates, dtype=np.float64)
    z = np.asarray(z, dtype=np.float64)
    n, r = Q.shape
    S = np.zeros((r, r))
    block = 512
    for v, phi in ((v1, phi1), (v2, phi2)):
        if v == 0.0:
            continue
        KQ = np.zeros((n, r))
        for start in range(0, n, block):
            dd = dates[start:start + block, None] - dates[None, :]
            K = phi ** np.abs(dd)
            KQ[start:start + block] = K @ Q
        S = S + v * (Q.T @ KQ)
    S = S + v0 * np.eye(r)
    try:
        L = np.linalg.cholesky(S)
    except np.linalg.LinAlgError:
        return np.inf
    diag = np.diag(L)
    if np.any(~np.isfinite(diag)) or np.any(diag <= 0.0):
        return np.inf
    try:
        w = np.linalg.solve(L, z)
    except np.linalg.LinAlgError:
        return np.inf
    val = np.sum(np.log(diag)) + 0.5 * float(np.dot(w, w))
    if not np.isfinite(val):
        return np.inf
    return float(val)
