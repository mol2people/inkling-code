import numpy as np


def reml(y, X, A, D, s):
    """Restricted negative log likelihood for y = X beta + e, e ~ N(0, exp(s)*A + D).

    Cholesky-whitens y and X, uses reduced QR on the whitened design, and forms the
    residual energy and both log determinants from the Cholesky factor and R matrix.
    Complexity is O(n^3) time and O(n^2) memory (small dense arrays); no explicit
    inverse, dense residual projector, or normal equations are used.
    """
    y = np.asarray(y, dtype=float).reshape(-1)
    X = np.asarray(X, dtype=float)
    A = np.asarray(A, dtype=float)
    D = np.asarray(D, dtype=float)
    s = float(s)
    n = y.shape[0]
    p = X.shape[1]

    V = np.exp(s) * A + D
    L = np.linalg.cholesky(V)

    # Whiten:  y~ = L^{-1} y,  X~ = L^{-1} X
    y_w = np.linalg.solve(L, y)
    X_w = np.linalg.solve(L, X)

    logdet_V = 2.0 * np.log(np.diag(L)).sum()

    # Reduced QR of whitened design: X_w = Q R, Q^T Q = I.
    Q, R = np.linalg.qr(X_w, mode="reduced")
    logdet_XWXW = 2.0 * np.log(np.abs(np.diag(R))).sum()

    # Residual energy in whitened space after projecting out the fixed effects.
    t = Q.T @ y_w
    rem = y_w - Q @ t
    energy = rem @ rem

    nll = 0.5 * ((n - p) * np.log(2.0 * np.pi) + logdet_V + logdet_XWXW + energy)
    return float(nll)
