import numpy as np

def reml(y, X, A, D, s):
    y = np.asarray(y, dtype=float).reshape(-1)
    X = np.asarray(X, dtype=float)
    A = np.asarray(A, dtype=float)
    D = np.asarray(D, dtype=float)
    n, p = X.shape
    C = np.linalg.cholesky(np.exp(s) * A + D)
    W = np.linalg.solve(C, np.column_stack([y, X]))
    yt, Xt = W[:, 0], W[:, 1:]
    Q, R = np.linalg.qr(Xt, mode='reduced')
    e = yt - Q @ (Q.T @ yt)
    rss = e @ e
    logdetV = 2.0 * np.sum(np.log(np.diag(C)))
    logdetXVX = 2.0 * np.sum(np.log(np.abs(np.diag(R))))
    return float(0.5 * ((n - p) * np.log(2.0 * np.pi) + logdetV + logdetXVX + rss))