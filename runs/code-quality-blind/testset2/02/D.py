import numpy as np

def ar1_profile(y, t, phi):
    y = np.asarray(y, dtype=float).reshape(-1)
    t = np.asarray(t).reshape(-1)
    n = y.size
    s = np.max(np.abs(y))
    if s == 0.0:
        return -np.inf
    ex = int(np.frexp(s)[1])
    z = np.ldexp(y, -ex)                     # exact power-of-two scaling
    g = np.diff(t).astype(float)
    with np.errstate(divide='ignore'):
        L = np.log(float(phi))
    gL = g * L if phi > 0 else np.full(g.shape, -np.inf)
    q = np.exp(gL)
    om = -np.expm1(gL)                       # 1 - q, accurate near q = 1
    denom = om * (1.0 + q)                   # 1 - q^2
    a, b = z[1:], z[:-1]
    near = q > 0.5
    e = np.where(near, (a - b) + om * b, a - q * b)
    S = z[0] * z[0] + np.sum(e * e / denom)
    logdet = np.sum(np.log(om) + np.log1p(q))
    return float(n * (2.0 * ex * np.log(2.0) + np.log(S / n)) + logdet)