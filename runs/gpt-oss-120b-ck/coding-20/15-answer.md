<!-- profile=gpt-oss-120b-ck qid=15 ts=2026-12-16T15:04:00 -->
<!-- answer -->
import numpy as np

def reml(y, X, A, D, s):
    """Restricted log‑likelihood for V = exp(s)*A + D.
    Uses Cholesky whitening and reduced QR on the whitened design.
    """
    y = np.asarray(y, dtype=np.float64)
    X = np.asarray(X, dtype=np.float64)
    A = np.asarray(A, dtype=np.float64)
    D = np.asarray(D, dtype=np.float64)
    V = np.exp(s) * A + D
    # Cholesky of V (lower)
    L = np.linalg.cholesky(V)
    # whiten y and X
    y_w = np.linalg.solve(L, y)
    X_w = np.linalg.solve(L, X)
    # reduced QR on X_w (n x p) -> Q (n x p), R (p x p)
    Q, R = np.linalg.qr(X_w, mode='reduced')
    # residual energy
    proj = Q @ (Q.T @ y_w)
    resid = y_w - proj
    resid_sq = np.dot(resid, resid)
    # log determinants
    logV = 2.0 * np.sum(np.log(np.diag(L)))
    logXR = 2.0 * np.sum(np.log(np.abs(np.diag(R))))
    n = y.shape[0]
    p = X.shape[1]
    nll = 0.5 * ((n - p) * np.log(2 * np.pi) + logV + logXR + resid_sq)
    return nll
