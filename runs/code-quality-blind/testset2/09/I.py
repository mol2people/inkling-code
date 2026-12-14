import numpy as np


def rts_smooth(y, t, var, phi, noise):
    """Posterior mean and marginal variance of a stationary AR(1) latent process.

    Complexity: O(n) time and O(n) memory using a Kalman filter with Joseph-form
    covariance updates followed by a Rauch-Tung-Striebel backward smoother.
    Variances are clipped at zero and inputs are preserved.
    """
    y = np.asarray(y, dtype=np.float64)
    t = np.asarray(t, dtype=np.float64)
    n = y.size
    var = float(var)
    phi = float(phi)
    R = float(noise)
    logphi = np.log1p(phi - 1.0) if phi > 0.0 else -np.inf
    m = np.empty(n, dtype=np.float64)
    P = np.empty(n, dtype=np.float64)
    mp = np.empty(n, dtype=np.float64)
    Pp = np.empty(n, dtype=np.float64)
    mp[0] = 0.0
    Pp[0] = var
    for k in range(n):
        if k > 0:
            z = (t[k] - t[k - 1]) * logphi
            q = np.exp(z)
            q2 = q * q
            om = -np.expm1(2.0 * z)
            mp[k] = q * m[k - 1]
            Pp[k] = q2 * P[k - 1] + var * om
        S = Pp[k] + R
        K = Pp[k] / S
        omk = R / S
        m[k] = mp[k] + K * (y[k] - mp[k])
        P[k] = omk * omk * Pp[k] + K * K * R
    ms = m.copy()
    Ps = P.copy()
    for k in range(n - 2, -1, -1):
        z = (t[k + 1] - t[k]) * logphi
        q = np.exp(z)
        J = P[k] * q / Pp[k + 1]
        ms[k] = m[k] + J * (ms[k + 1] - mp[k + 1])
        Ps[k] = P[k] + J * J * (Ps[k + 1] - Pp[k + 1])
    return ms, np.maximum(Ps, 0.0)