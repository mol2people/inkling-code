<!-- profile=gpt-6-luna-low-ck qid=2 ts=2026-12-15T13:31:42+01:00 -->
<!-- answer -->
import numpy as np

def ar1_profile(y, t, phi):
    y = np.asarray(y, dtype=np.float64)
    t = np.asarray(t)
    n = y.size
    scale = np.max(np.abs(y))
    if scale == 0.0:
        return -np.inf
    z = y / scale
    if n == 1:
        s_scaled = z[0] * z[0]
        logdet = 0.0
    else:
        gaps = np.diff(t).astype(np.float64)
        if phi == 0.0:
            q = np.zeros(n - 1, dtype=np.float64)
            one_minus_q2 = np.ones(n - 1, dtype=np.float64)
        else:
            log_phi = np.log(float(phi))
            log_q = gaps * log_phi
            one_minus_q2 = -np.expm1(2.0 * log_q)
            q = np.exp(log_q)
        residual = z[1:] - q * z[:-1]
        s_scaled = z[0] ** 2 + np.sum((residual * residual) / one_minus_q2)
        logdet = np.sum(np.log(one_minus_q2))
    log_s = 2.0 * np.log(scale) + np.log(s_scaled)
    return n * (log_s - np.log(float(n))) + logdet
