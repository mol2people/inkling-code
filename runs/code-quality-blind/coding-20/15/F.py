import numpy as np

def reml(y, X, A, D, s):
    """Restricted negative log likelihood for V = exp(s)*A + D:
    0.5 * [(n-p) log(2 pi) + log|V| + log|X^T V^-1 X| + y^T P y],
    with y^T P y computed from the Cholesky whitening and the reduced QR of
    the whitened design. No explicit inverse, dense residual projector or
    normal equations; O(n p^2 + p^3) work."""
    y = np.asarray(y, dtype=float).ravel()
    X = np.asarray(X, dtype=float)
    A = np.asarray(A, dtype=float)
    D = np.asarray(D, dtype=float)
    n, p = X.shape
    V = np.exp(s) * A + D
    C = np.linalg.cholesky(V)                 # V = C C^T, C lower triangular
    yt = np.linalg.solve(C, y)                # C^-1 y
    Xt = np.linalg.solve(C, X)                # C^-1 X
    Q, R = np.linalg.qr(Xt)                   # X~^T X~ = R^T R
    resid = yt - Q @ (Q.T @ yt)
    energy = resid @ resid
    logdetV = 2.0 * np.log(np.diag(C)).sum()
    logdetFE = 2.0 * np.log(np.abs(np.diag(R))).sum()
    return 0.5 * ((n - p) * np.log(2.0 * np.pi) + logdetV + logdetFE + energy)