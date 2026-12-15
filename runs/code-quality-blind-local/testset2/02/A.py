import numpy as np
import math

_CA = 134217729.0  # 2**27 + 1

def _fma_add(a, b, c):
    # accurate a*b + c (Dekker TwoProd + TwoSum), one final rounding
    p = a * b
    t = _CA * a
    ahi = t - (t - a)
    alo = a - ahi
    t = _CA * b
    bhi = t - (t - b)
    blo = b - bhi
    e = alo * bhi + ahi * blo + alo * blo - (p - ahi * bhi)
    s = c + p
    z = s - c
    err = (c - (s - z)) + (p - z)
    return s + (e + err)

def _logsumexp(logs):
    m = max(logs)
    s = 0.0
    for l in logs:
        s += math.exp(l - m)
    return m + math.log(s)

def ar1_profile(y, t, phi):
    y = np.asarray(y, dtype=float)
    t = np.asarray(t, dtype=float)
    n = y.shape[0]
    if not np.any(y != 0.0):
        return -math.inf

    if phi == 0.0:
        # q_i = 0 for all gaps >= 1
        term_logs = []
        for i in range(n):
            v = y[i]
            if v != 0.0:
                term_logs.append(2.0 * math.log(abs(v)))
        sum_log_d = 0.0
        log_phi = None
    else:
        log_phi = math.log(phi)
        term_logs = []
        sum_log_d = 0.0
        prev = y[0]
        if prev != 0.0:
            term_logs.append(2.0 * math.log(abs(prev)))
        for i in range(1, n):
            gap = t[i] - t[i - 1]
            x = gap * log_phi
            d = -math.expm1(2.0 * x)   # 1 - q^2 = 1 - exp(2x)
            log_d = math.log(d)
            q = math.exp(x)
            r = _fma_add(q, prev, -y[i])  # q*prev - y_i, cancellation-safe
            if r != 0.0:
                term_logs.append(2.0 * math.log(abs(r)) - log_d)
            sum_log_d += log_d
            prev = y[i]

    if not term_logs:
        return -math.inf
    log_S = _logsumexp(term_logs)
    return n * (log_S - math.log(n)) + sum_log_d
