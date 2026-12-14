import numpy as np

def reml(y, X, A, D, s):
    y = np.asarray(y, dtype=float)
    X = np.asarray(X, dtype=float)
    n, p = X.shape
    V = np.exp(s) * np.asarray(A, dtype=float) + np.asarray(D, dtype=float)
    V = 0.5 * (V + V.T)
    Lc = np.linalg.cholesky(V)
    yw = np.linalg.solve(Lc, y)
    Xw = np.linalg.solve(Lc, X)
    Qx, Rx = np.linalg.qr(Xw, mode='reduced')
    res = yw - Qx @ (Qx.T @ yw)
    rss = res @ res
    logdet_V = 2.0 * np.sum(np.log(np.diag(Lc)))
    logdet_X = 2.0 * np.sum(np.log(np.abs(np.diag(Rx))))
    return 0.5 * ((n - p) * np.log(2.0 * np.pi) + logdet_V + logdet_X + rss)