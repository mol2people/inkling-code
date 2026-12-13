import numpy as np


def rts_smooth(y, t, var, phi, noise):
    y = np.asarray(y, dtype=np.float64)
    t = np.asarray(t, dtype=np.float64)
    n = y.size
    var = float(var)
    noise = float(noise)
    logphi = np.log(float(phi))
    mp = np.empty(n)
    pp = np.empty(n)
    mf = np.empty(n)
    pf = np.empty(n)
    m = 0.0
    p = var
    for k in range(n):
        if k > 0:
            lg = (t[k] - t[k - 1]) * logphi
            q = np.exp(lg)
            om = -np.expm1(2.0 * lg)  # 1 - q**2
            m = q * m
            p = q * q * p + var * om
        mp[k] = m
        pp[k] = p
        s = p + noise
        gain = p / s
        m = m + gain * (y[k] - m)
        p = (1.0 - gain) ** 2 * p + gain * gain * noise
        mf[k] = m
        pf[k] = p
    ms = mf.copy()
    ps = pf.copy()
    for k in range(n - 2, -1, -1):
        q = np.exp((t[k + 1] - t[k]) * logphi)
        j = q * pf[k] / pp[k + 1]
        ms[k] = mf[k] + j * (ms[k + 1] - mp[k + 1])
        ps[k] = pf[k] + j * j * (ps[k + 1] - pp[k + 1])
    return ms, np.maximum(ps, 0.0)
