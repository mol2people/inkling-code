import numpy as np


def reml_subspace_nll(z, Q, dates, v1, phi1, v2, phi2, v0):
    z = np.asarray(z, dtype=np.float64)
    Q = np.asarray(Q, dtype=np.float64)
    t = np.asarray(dates, dtype=np.float64)
    n, r = Q.shape
    v1, phi1 = float(v1), float(phi1)
    v2, phi2 = float(v2), float(phi2)
    v0 = float(v0)

    def gram(phi):
        out = np.empty((n, r), dtype=np.float64)
        chunk = 256
        with np.errstate(all="ignore"):
            for a0 in range(0, n, chunk):
                a1 = min(n, a0 + chunk)
                dt = np.abs(t[a0:a1, None] - t[None, :])
                out[a0:a1] = (phi ** dt) @ Q
            return Q.T @ out

    S = v1 * gram(phi1) + v2 * gram(phi2)
    S = S + v0 * np.eye(r)
    try:
        L = np.linalg.cholesky(S)
    except np.linalg.LinAlgError:
        return np.inf
    a = np.linalg.solve(L, z)
    val = float(np.sum(np.log(np.diag(L))) + 0.5 * (a @ a))
    return val if np.isfinite(val) else np.inf
