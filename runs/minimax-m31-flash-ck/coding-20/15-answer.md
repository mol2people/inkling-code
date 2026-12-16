<!-- profile=minimax-m31-flash-ck qid=15 ts=2026-12-16T00:52:49+01:00 -->
<!-- answer -->
import numpy as np


def reml(y, X, A, D, s):
    """Restricted negative log likelihood for V = exp(s) * A + D.

    Returns 0.5 * [ (n-p) log(2 pi) + log|V| + log|X^T V^{-1} X| + RSS ] with
    RSS the residual sum of squares at the generalised least squares fit.  The
    determinant term of the fixed effects is included, but no design-only
    normalisation is applied.

    The covariance is whitened with a Cholesky factor and the whitened design
    is reduced-QR factorised, so both log determinants and the residual energy
    come from those factors; no inverse, residual projector or normal
    equations are formed.  Cost is O(n^3) time and O(n^2) memory.
    """
    y = np.asarray(y, dtype=np.float64).ravel()
    X = np.asarray(X, dtype=np.float64)
    A = np.asarray(A, dtype=np.float64)
    D = np.asarray(D, dtype=np.float64)
    n, p = X.shape

    V = np.exp(float(s)) * A + D
    V = 0.5 * (V + V.T)
    C = np.linalg.cholesky(V)                    # V = C C^T

    Xw = np.linalg.solve(C, X)                   # whitened design
    yw = np.linalg.solve(C, y)                   # whitened response

    Q, R = np.linalg.qr(Xw, mode='reduced')
    beta = np.linalg.solve(R, Q.T @ yw)
    resid = yw - Xw @ beta
    rss = float(resid @ resid)

    logdet_v = 2.0 * float(np.sum(np.log(np.diag(C))))
    logdet_xtvix = 2.0 * float(np.sum(np.log(np.abs(np.diag(R)))))

    return 0.5 * ((n - p) * np.log(2.0 * np.pi) + logdet_v + logdet_xtvix + rss)
