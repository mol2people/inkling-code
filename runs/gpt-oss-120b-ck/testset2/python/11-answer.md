<!-- profile=gpt-oss-120b-ck qid=11 ts=2026-12-16T15:16:00 -->
<!-- answer -->
import numpy as np

def reml_subspace_nll(z, Q, dates, v1, phi1, v2, phi2, v0):
    """Subspace REML negative log‑likelihood.
    Implements S = v1*Q.T@K(phi1)@Q + v2*Q.T@K(phi2)@Q + v0*I.
    Returns log(det(L)) + 0.5*||L^{-1}z||^2 or +inf on failure.
    """
    z = np.asarray(z, dtype=np.float64)
    Q = np.asarray(Q, dtype=np.float64)
    dates = np.asarray(dates, dtype=np.int64)
    n = dates.size
    r = Q.shape[1]
    # build K matrices via outer differences
    diff = np.abs(dates[:, None] - dates[None, :])
    K1 = phi1 ** diff
    K2 = phi2 ** diff
    # compute Q.T @ K @ Q without forming n×n for each? Here we form for simplicity.
    try:
        M1 = Q.T @ (K1 @ Q)
        M2 = Q.T @ (K2 @ Q)
        S = v1 * M1 + v2 * M2 + v0 * np.eye(r, dtype=np.float64)
        L = np.linalg.cholesky(S)
        logdet = np.sum(np.log(np.diag(L)))
        x = np.linalg.solve(L, z)
        nll = logdet + 0.5 * np.dot(x, x)
        if not np.isfinite(nll):
            return np.inf
        return nll
    except Exception:
        return np.inf
