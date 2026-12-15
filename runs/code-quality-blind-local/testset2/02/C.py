import math
import numpy as np


def ar1_profile(y, t, phi):
    """Profile negative log likelihood of a zero-mean stationary Gaussian
    AR(1) observed at strictly increasing integer days.

    q_i = phi**(t_i - t_{i-1});
    S   = y_0^2 + sum_{i>=1} (y_i - q_i y_{i-1})^2 / (1 - q_i^2);
    returns n*log(S/n) + sum_{i>=1} log(1 - q_i^2)  (additive constants omitted).
    Returns -inf when every y is zero.  O(n) time, O(n) memory.

    Numerical guarantee: y is rescaled by an exact power of two (via frexp/ldexp)
    so S cannot overflow or underflow across magnitudes 1e-200..1e200; log(phi)
    is formed with log1p so it is accurate when phi is within 1e-13 of 1; q_i,
    1-q_i, 1-q_i^2 and log(1-q_i^2) are computed with exp/expm1/log1p, and the
    residual y_i - q_i y_{i-1} as (y_i - y_{i-1}) + (1-q_i) y_{i-1} to avoid
    cancellation near q_i = 1, giving ~1e-16 relative accuracy overall.
    """
    y = np.asarray(y, dtype=np.float64)
    t = np.asarray(t)
    n = y.size
    if n == 0 or not np.any(y != 0.0):
        return -math.inf

    # Scale y by a power of two (exact) so S never over/underflows.
    amax = float(np.max(np.abs(y)))
    _, e = math.frexp(amax)          # amax = m * 2**e, m in [0.5, 1)
    r = np.ldexp(y, -e)              # r = y / 2**e, exact

    # log(phi), accurately even when phi is within 1e-13 of 1.
    if phi == 0.0:
        logphi = -math.inf
    elif phi >= 0.5:                 # 1 - phi is exact here (Sterbenz)
        logphi = math.log1p(-(1.0 - phi))
    else:
        logphi = math.log(phi)

    g = np.diff(t.astype(np.int64)).astype(np.float64)
    x = g * logphi                   # log q_i, <= 0
    q = np.exp(x)
    d = -np.expm1(x)                 # 1 - q_i, accurate even for tiny 1-q

    yp = r[:-1]
    ym = r[1:]
    near = q > 0.5                   # q close enough to 1 that 1-q^2 needs care
    w = np.empty_like(q)            # 1 - q^2
    logw = np.empty_like(q)         # log(1 - q^2)
    num = np.empty(n - 1)           # y_i - q_i y_{i-1}

    qn = q[near]; dn = d[near]
    w[near] = dn * (1.0 + qn)
    logw[near] = np.log(dn) + np.log1p(qn)
    # (y_i - y_{i-1}) + (1 - q_i) y_{i-1}: avoids cancellation when q_i ~ 1
    num[near] = (ym[near] - yp[near]) + dn * yp[near]

    qf = q[~near]
    w[~near] = 1.0 - qf * qf
    logw[~near] = np.log1p(-qf * qf)
    num[~near] = ym[~near] - qf * yp[~near]

    S = float(r[0]) ** 2 + float(np.sum((num * num) / w))
    return (n * math.log(S / n) + float(np.sum(logw))
            + 2.0 * n * e * math.log(2.0))
