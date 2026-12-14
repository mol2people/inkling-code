import numpy as np

def rts_smooth(y, t, var, phi, noise):
    y = np.asarray(y, dtype=float)
    t = np.asarray(t)
    n = y.shape[0]
    var = float(var); noise = float(noise); phi = float(phi)
    lp = np.log1p(phi - 1.0) if phi >= 0.5 else np.log(phi)
    dt = np.diff(t).astype(float)
    q = np.exp(dt * lp)                                  # q_k, k = 1..n-1
    Qn = var * (-np.expm1(2.0 * dt * lp))                # var * (1 - q^2), stable near phi = 1
    mf = np.empty(n); Pf = np.empty(n)                   # filtered
    mp_ = np.empty(n); Pp = np.empty(n)                  # predicted
    m, P = 0.0, var
    for k in range(n):
        if k > 0:
            m, P = q[k - 1] * mf[k - 1], q[k - 1] ** 2 * Pf[k - 1] + Qn[k - 1]
        mp_[k], Pp[k] = m, P
        S = P + noise
        K = P / S
        m = m + K * (y[k] - m)
        P = (1.0 - K) ** 2 * P + K * K * noise           # Joseph form
        mf[k], Pf[k] = m, P
    ms = mf.copy(); Ps = Pf.copy()
    for k in range(n - 2, -1, -1):
        J = Pf[k] * q[k] / Pp[k + 1]
        ms[k] = mf[k] + J * (ms[k + 1] - mp_[k + 1])
        Ps[k] = Pf[k] + J * J * (Ps[k + 1] - Pp[k + 1])
    return ms, np.maximum(Ps, 0.0)