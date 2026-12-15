<!-- profile=gpt-6-luna-low-ck qid=15 ts=2026-12-15T13:31:42+01:00 -->
<!-- answer -->
import numpy as np

def reml(y, X, A, D, s):
    y = np.asarray(y, dtype=np.float64)
    X = np.asarray(X, dtype=np.float64)
    A = np.asarray(A, dtype=np.float64)
    D = np.asarray(D, dtype=np.float64)
    C = np.linalg.cholesky(np.exp(float(s)) * A + D)
    yw = np.linalg.solve(C, y)
    Xw = np.linalg.solve(C, X)
    Q, R = np.linalg.qr(Xw, mode='reduced')
    residual = yw - Q @ (Q.T @ yw)
    rss = float(residual @ residual)
    logdet_v = 2.0 * np.sum(np.log(np.diag(C)))
    logdet_x = 2.0 * np.sum(np.log(np.abs(np.diag(R))))
    dof = y.shape[0] - X.shape[1]
    return 0.5 * (dof * np.log(2.0 * np.pi) + logdet_v + logdet_x + rss)
