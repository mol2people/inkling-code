import numpy as np


def reml(y, X, A, D, s):
    """Restricted negative log likelihood for V = exp(s)*A + D.

    Returns (n-p)/2*log(2*pi) + 1/2*log|V| + 1/2*log|X^T V^{-1} X|
           + 1/2 * [y^T V^{-1} y - y^T V^{-1} X (X^T V^{-1} X)^{-1} X^T V^{-1} y].

    Uses Cholesky whitening (solve against L) and a reduced QR of the
    whitened design; no explicit inverses, residual projector or normal
    equations are formed. O(n^3) time (dominated by Cholesky/QR), O(n^2)
    memory. The residual energy is clamped at zero to guard tiny negative
    values from roundoff.
    """
    y = np.asarray(y, dtype=float)
    X = np.asarray(X, dtype=float)
    A = np.asarray(A, dtype=float)
    D = np.asarray(D, dtype=float)
    s = float(s)

    V = np.exp(s) * A + D
    n = V.shape[0]
    p = X.shape[1]

    L = np.linalg.cholesky(V)
    z_y = np.linalg.solve(L, y)
    Z = np.linalg.solve(L, X)          # whitened design L^{-1} X, (n, p)

    Q, R = np.linalg.qr(Z, mode='reduced')
    qy = Q.T @ z_y
    resid = z_y @ z_y - qy @ qy        # ||(I - QQ^T) z_y||^2
    resid = np.maximum(resid, 0.0)

    logdet_V = 2.0 * np.sum(np.log(np.diag(L)))
    logdet_XX = 2.0 * np.sum(np.log(np.abs(np.diag(R))))

    return (0.5 * (n - p) * np.log(2.0 * np.pi)
            + 0.5 * logdet_V
            + 0.5 * logdet_XX
            + 0.5 * resid)
