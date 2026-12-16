<!-- profile=minimax-m31-flash-ck qid=2 ts=2026-12-16T00:52:49+01:00 -->
<!-- answer -->
import math

import numpy as np


def ar1_profile(y, t, phi):
    """Profile negative log likelihood of a zero-mean stationary AR(1).

    With q_i = phi^(t_i - t_(i-1)) the innovation sum of squares is
    S = y_0^2 + sum_{i>=1} (y_i - q_i y_(i-1))^2 / (1 - q_i^2) and the
    returned value is n log(S/n) + sum_{i>=1} log(1 - q_i^2) (additive
    constants omitted); it is -inf when every y is zero.

    Everything is evaluated in log space so that series with magnitudes from
    1e-200 to 1e200 neither overflow nor underflow, and the factors
    q_i = exp(dt log phi) and 1 - q_i^2 are formed with log1p/expm1 so that
    phi within 1e-13 of 1 keeps full relative accuracy.  Cost is O(n) time
    and O(n) memory.
    """
    y = np.asarray(y, dtype=np.float64).ravel()
    t = np.asarray(t, dtype=np.float64).ravel()
    n = y.size
    phi = float(phi)

    if n == 1:
        if y[0] == 0.0:
            return -np.inf
        return float(2.0 * np.log(np.abs(y[0])) - np.log(1.0))

    dt = np.diff(t)
    if phi == 0.0:
        x = np.full(dt.shape, -np.inf)
    else:
        log_phi = math.log1p(phi - 1.0)
        x = dt * log_phi
    with np.errstate(over='ignore', under='ignore', invalid='ignore'):
        q = np.exp(x)
        omq = -np.expm1(x)                 # 1 - q, accurate for small 1 - q
        den = omq * (1.0 + q)              # 1 - q^2
    log_den = np.log(den)

    with np.errstate(invalid='ignore', divide='ignore'):
        log_y0 = 2.0 * np.log(np.abs(y[0])) if y[0] != 0.0 else -np.inf
        d = y[1:] - q * y[:-1]
        log_terms = 2.0 * np.log(np.abs(d)) - log_den
    log_terms = np.where(np.isfinite(log_terms), log_terms, -np.inf)
    log_terms = np.concatenate(([log_y0], log_terms))

    m = np.max(log_terms)
    if not np.isfinite(m):
        return -np.inf
    log_s = m + np.log(np.sum(np.exp(log_terms - m)))

    value = n * (log_s - math.log(n)) + float(np.sum(log_den))
    return float(value)
