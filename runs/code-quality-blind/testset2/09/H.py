import numpy as np


def rts_smooth(y, t, var, phi, noise):
    """Exact posterior means and marginal variances of each latent AR(1) state
    x_k (x_0 ~ N(0, var), x_k = q_k x_(k-1) + e_k, q_k = phi^(gap),
    Var(e_k) = var(1-q_k^2)) given all observations y_k = x_k + N(0, noise).
    Kalman filter with Joseph-form filtered covariance, then RTS smoother.
    O(n) time, O(n) memory; variances clipped at zero."""
    y = np.asarray(y, dtype=float).ravel()
    t = np.asarray(t, dtype=float).ravel()
    n = y.size
    g = np.diff(t)
    lp = np.log1p(phi - 1.0)                 # log(phi), accurate near 1
    q = np.exp(g * lp)
    one_m_q = -np.expm1(g * lp)
    v_e = var * (one_m_q * (2.0 - one_m_q))  # var*(1-q^2), accurate near 1

    xf = np.empty(n)                          # filtered means
    Pf = np.empty(n)                          # filtered variances
    xp = np.empty(n)                          # predicted means
    Pp = np.empty(n)                          # predicted variances
    xp[0] = 0.0
    Pp[0] = var
    K = Pp[0] / (Pp[0] + noise)
    xf[0] = xp[0] + K * (y[0] - xp[0])
    Pf[0] = (1.0 - K) ** 2 * Pp[0] + K * K * noise   # Joseph form (scalar)
    for k in range(1, n):
        xp[k] = q[k - 1] * xf[k - 1]
        Pp[k] = q[k - 1] ** 2 * Pf[k - 1] + v_e[k - 1]
        K = Pp[k] / (Pp[k] + noise)
        xf[k] = xp[k] + K * (y[k] - xp[k])
        Pf[k] = (1.0 - K) ** 2 * Pp[k] + K * K * noise
    xs = xf.copy()
    Ps = Pf.copy()
    for k in range(n - 2, -1, -1):
        C = q[k] * Pf[k] / Pp[k + 1]
        xs[k] = xf[k] + C * (xs[k + 1] - xp[k + 1])
        Ps[k] = Pf[k] + C * C * (Ps[k + 1] - Pp[k + 1])
    return xs, np.maximum(Ps, 0.0)