import numpy as np

def rts_smooth(y, t, var, phi, noise):
    """Posterior mean and marginal variance of an AR(1) state given all data.

    State x_0 ~ N(0, var), x_k = q_k x_{k-1} + e_k with q_k =
    phi^(t_k - t_{k-1}) and Var(e_k) = var (1 - q_k^2); observation
    y_k = x_k + N(0, noise). Computed with a forward Kalman filter (filtered
    covariance kept in Joseph form) and a Rauch-Tung-Striebel backward pass.
    q and 1 - q^2 use exp/expm1 with log1p so phi within 1e-13 of 1 stays
    cancellation-free. Returns two float arrays of length n; variances are
    clipped at zero.
    """
    y = np.asarray(y, dtype=np.float64)
    t = np.asarray(t)
    if t.dtype.kind in 'iub':
        t = t.astype(np.int64)
    var = float(var)
    phi = float(phi)
    noise = float(noise)
    n = y.size
    gaps = np.diff(t).astype(np.float64) if n > 1 else np.array([])
    logphi = np.log1p(phi - 1.0)
    x = gaps * logphi
    q = np.exp(x)                  # q_k for k = 1..n-1
    omq2 = -np.expm1(2.0 * x)      # 1 - q^2

    mf = np.empty(n)
    Pf = np.empty(n)
    mP = np.empty(n)
    PP = np.empty(n)
    mP[0] = 0.0
    PP[0] = var
    mf[0] = 0.0
    Pf[0] = var
    for k in range(n):
        if k == 0:
            mpk, PPk = mP[0], PP[0]
        else:
            mpk = q[k - 1] * mf[k - 1]
            PPk = q[k - 1] * q[k - 1] * Pf[k - 1] + var * omq2[k - 1]
            mP[k] = mpk
            PP[k] = PPk
        S = PPk + noise
        K = PPk / S
        mf[k] = mpk + K * (y[k] - mpk)
        Pf[k] = (1.0 - K) ** 2 * PPk + K * K * noise     # Joseph form

    ms = np.empty(n)
    Ps = np.empty(n)
    ms[n - 1] = mf[n - 1]
    Ps[n - 1] = Pf[n - 1]
    for k in range(n - 2, -1, -1):
        G = Pf[k] * q[k] / PP[k + 1]
        ms[k] = mf[k] + G * (ms[k + 1] - mP[k + 1])
        Ps[k] = Pf[k] + G * (Ps[k + 1] - PP[k + 1]) * G
    Ps = np.clip(Ps, 0.0, None)
    return ms, Ps