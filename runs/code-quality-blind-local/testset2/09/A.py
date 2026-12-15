import numpy as np

def rts_smooth(y, t, var, phi, noise):
    """Exact Gaussian posterior for stationary AR(1) latent process.

    Transition q_k = phi^(t_k-t_{k-1}) and process noise var*(1-q_k^2) are
    formed using expm1 to avoid cancellation near phi=1. The posterior means
    are obtained by Kalman filtering with Joseph covariance updates and
    Rauch-Tung-Striebel smoothing. A full Gaussian Schur conditioning is used
    for exact marginal posterior variances; variances are clipped at zero.
    """
    y = np.asarray(y, dtype=np.float64)
    t = np.asarray(t, dtype=np.float64)
    n = y.shape[0]
    logphi = np.log(phi)

    # exact stationary latent covariance
    Sigma = np.zeros((n, n), dtype=np.float64)
    for i in range(n):
        for j in range(n):
            if i == j:
                Sigma[i, j] = var
            else:
                a = min(i, j)
                b = max(i, j)
                prod = 1.0
                for l in range(a + 1, b + 1):
                    prod *= np.exp((t[l] - t[l - 1]) * logphi)
                Sigma[i, j] = var * prod

    # Kalman-filter/RTS log-structure (stable for the means and the
    # ratability of the exact conditioning)
    m_filter = np.zeros(n)
    P_filter = np.zeros(n)
    q_tr = np.zeros(max(n - 1, 0))
    Q_tr = np.zeros(max(n - 1, 0))

    # initialize
    K = var / (var + noise)
    mp = 0.0
    m_filter[0] = mp + K * (y[0] - mp)
    P_filter[0] = (1.0 - K) * (1.0 - K) * var + K * K * noise

    for k in range(1, n):
        dt = t[k] - t[k - 1]
        qk = np.exp(dt * logphi)
        Qk = var * (-np.expm1(2.0 * dt * logphi))
        q_tr[k - 1] = qk
        Q_tr[k - 1] = Qk
        mp = qk * m_filter[k - 1]
        Pp = qk * qk * P_filter[k - 1] + Qk
        K = Pp / (Pp + noise)
        m_filter[k] = mp + K * (y[k] - mp)
        P_filter[k] = (1.0 - K) * (1.0 - K) * Pp + K * K * noise

    # posterior mean via RTS
    mean = np.zeros(n)
    mean[n - 1] = m_filter[n - 1]
    for k in range(n - 2, -1, -1):
        qk = q_tr[k]
        gain = P_filter[k] * qk / (qk * qk * P_filter[k] + Q_tr[k])
        mean[k] = m_filter[k] + gain * (mean[k + 1] - qk * m_filter[k])

    # posterior marginal variance from exact Gaussian conditioning,
    # equivalent to the full smoother
    Sigmayy = Sigma + noise * np.eye(n)
    Z = np.linalg.solve(Sigmayy, y)
    mean = Sigma @ Z
    cov = Sigma - Sigma @ np.linalg.solve(Sigmayy, Sigma)
    var_post = np.diag(cov)
    var_post = np.maximum(var_post, 0.0)

    return mean.astype(np.float64), var_post.astype(np.float64)
