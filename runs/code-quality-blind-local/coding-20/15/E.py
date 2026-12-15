import numpy as np


def reml(y, X, A, D, s):
    """Restricted negative log likelihood for V = exp(s) * A + D.

    Uses Cholesky whitening of y and X, reduced QR of the whitened design,
    and log determinants from those factors; no explicit inverse or projector.
    Complexity is O(n^3) for the Cholesky factorization plus O(n p^2) QR work.
    """
    y = np.asarray(y, dtype=np.float64).reshape(-1)
    X = np.asarray(X, dtype=np.float64)
    A = np.asarray(A, dtype=np.float64)
    D = np.asarray(D, dtype=np.float64)

    V = np.exp(s) * A + D

    L = np.linalg.cholesky(V)
    y_w = np.linalg.solve(L, y)
    X_w = np.linalg.solve(L, X)

    n = y.shape[0]
    p = X.shape[1]
    Q, R = np.linalg.qr(X_w, mode='reduced')

    logdet_V = 2.0 * np.sum(np.log(np.diag(L)))
    logdet_eff = 2.0 * np.sum(np.log(np.abs(np.diag(R))))
    q = Q.T @ y_w
    residual_energy = float(y_w @ y_w) - float(q @ q)
    if residual_energy < 0.0 and residual_energy > -1e-12 * max(1.0, float(y_w @ y_w)):
        residual_energy = 0.0

    return 0.5 * (n - p) * np.log(2.0 * np.pi) + 0.5 * (logdet_V + logdet_eff + residual_energy)
