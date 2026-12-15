import numpy as np


def _forward_substitute(L, B):
    """Solve L*Z = B for lower-triangular L, by forward substitution."""
    m = L.shape[0]
    Z = np.array(B, dtype=np.float64, copy=True)
    for i in range(m):
        Z[i] = (Z[i] - L[i, :i] @ Z[:i]) / L[i, i]
    return Z


def reml(y, X, A, D, s):
    """Restricted negative log likelihood for V = exp(s)*A + D.

    Returns
    -------
    float
        0.5 * ((n-p)*log(2*pi) + log|V| + log|X^T V^{-1} X| + whitened RSS)

    The covariance is formed as V = exp(s)*A + D and whitened by its
    Cholesky factor L (V = L L^T).  Both y and X are transformed by
    triangular solves with L, then the whitened design is reduced-QR
    factored (W = Q R).  log|V| comes from diag(L), the fixed-effect
    determinant log|X^T V^{-1} X| = log|R^T R| comes from diag(R), and
    the residual energy is ||z - Q Q^T z||^2.  No explicit inverse,
    dense residual projector, or normal equations are used.
    """
    y = np.asarray(y, dtype=np.float64)
    X = np.asarray(X, dtype=np.float64)
    A = np.asarray(A, dtype=np.float64)
    D = np.asarray(D, dtype=np.float64)
    n, p = X.shape

    V = np.exp(s) * A + D
    L = np.linalg.cholesky(V)                    # V = L L^T

    z = _forward_substitute(L, y)                # whitened response
    W = _forward_substitute(L, X)                # whitened design

    Q, R = np.linalg.qr(W, mode='reduced')       # W = Q R, Q orthonormal

    logdet_V = 2.0 * float(np.sum(np.log(np.diag(L))))
    # X^T V^{-1} X = W^T W = R^T R, so its log-determinant is
    # 2 * sum log |diag(R)| (signs cancel in the determinant).
    logdet_FX = 2.0 * float(np.sum(np.log(np.abs(np.diag(R)))))

    q = Q.T @ z                                  # fixed-effect component
    r = z - Q @ q                                # whitened residual
    rss = float(r @ r)

    return float(0.5 * ((n - p) * np.log(2.0 * np.pi)
                        + logdet_V + logdet_FX + rss))
