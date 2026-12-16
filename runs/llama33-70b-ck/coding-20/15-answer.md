<!-- profile=llama33-70b-ck qid=15 ts=2026-12-16T00:32:22+01:00 -->
<!-- answer -->
import numpy as np


def reml(y, X, A, D, s):
    """Return restricted negative log likelihood for V = exp(s) A + D."""
    y = np.asarray(y, dtype=np.float64)
    X = np.asarray(X, dtype=np.float64)
    A = np.asarray(A, dtype=np.float64)
    D = np.asarray(D, dtype=np.float64)
    s_value = np.asarray(s, dtype=np.float64).item()

    V = np.exp(s_value) * A + D
    Lv = np.linalg.cholesky(V)
    logdet_V = 2.0 * np.sum(np.log(np.diag(Lv)))

    yw = np.linalg.solve(Lv, y)
    Xw = np.linalg.solve(Lv, X)
    Qw, Rw = np.linalg.qr(Xw, mode="reduced")
    logdet_XtVinvX = 2.0 * np.sum(np.log(np.abs(np.diag(Rw))))

    projected = Qw.T @ yw
    residual = yw - Qw @ projected
    residual_energy = np.dot(residual, residual)

    n, p = X.shape
    return 0.5 * (
        logdet_V
        + logdet_XtVinvX
        + residual_energy
        + (n - p) * np.log(2.0 * np.pi)
    )
