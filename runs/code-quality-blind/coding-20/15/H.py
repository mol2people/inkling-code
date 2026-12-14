import numpy as np

def reml(y, X, A, D, s):
    """Restricted negative log-likelihood for y ~ N(X beta, V), V = exp(s) A + D.

    Returns (n-p)/2 log(2 pi) + 1/2 log|V| + 1/2 log|X' V^{-1} X| + 1/2 RSS,
    with RSS the whitened residual energy. Computed via Cholesky whitening of
    y and X, then reduced QR of the whitened design; both log-determinants come
    from the triangular factors (no inverse, no n x n projector, no normal
    equations).
    """
    y = np.asarray(y, dtype=np.float64)
    X = np.asarray(X, dtype=np.float64)
    A = np.asarray(A, dtype=np.float64)
    D = np.asarray(D, dtype=np.float64)
    s = float(s)
    n, p = X.shape

    V = np.exp(s) * A + D
    Lv = np.linalg.cholesky(V)                       # V = Lv Lv'
    logdetV = 2.0 * np.sum(np.log(np.diag(Lv)))

    yw = np.linalg.solve(Lv, y)                      # whitened response
    Xw = np.linalg.solve(Lv, X)                      # whitened design
    Q, R = np.linalg.qr(Xw, mode='reduced')

    logdetAA = 2.0 * np.sum(np.log(np.abs(np.diag(R))))   # log|X' V^{-1} X|
    resid = yw - Q @ (Q.T @ yw)
    RSS = float(resid @ resid)

    return 0.5 * (n - p) * np.log(2.0 * np.pi) + 0.5 * logdetV + 0.5 * logdetAA + 0.5 * RSS