<!-- profile=llama33-70b-ck qid=2 ts=2026-12-16T00:34:25+01:00 -->
<!-- answer -->
import math
import numpy as np


def ar1_profile(y, t, phi):
    y_arr = np.asarray(y, dtype=np.float64)
    t_arr = np.asarray(t)
    n = int(y_arr.shape[0])
    max_abs = float(np.max(np.abs(y_arr)))
    if max_abs == 0.0:
        return float("-inf")

    z = y_arr / max_abs
    phi = float(phi)
    if phi == 0.0:
        log_phi = None
    elif phi >= 0.5:
        log_phi = math.log1p(phi - 1.0)
    else:
        log_phi = math.log(phi)

    z0 = float(z[0])
    s_sum = z0 * z0
    s_comp = 0.0
    log_sum = 0.0
    log_comp = 0.0

    for i in range(1, n):
        gap = int(t_arr[i] - t_arr[i - 1])
        if phi == 0.0:
            q = 0.0
            denom = 1.0
            log_term = 0.0
        else:
            log_q = gap * log_phi
            if gap == 1:
                q = phi
            else:
                q = math.exp(log_q)
            if log_q > -0.34657359027997264:
                denom = -math.expm1(2.0 * log_q)
                log_term = math.log(denom)
            else:
                q2 = q * q
                denom = 1.0 - q2
                log_term = math.log1p(-q2)

        diff = float(z[i]) - q * float(z[i - 1])
        term = diff * diff / denom

        new_s = s_sum + term
        if abs(s_sum) >= abs(term):
            s_comp += (s_sum - new_s) + term
        else:
            s_comp += (term - new_s) + s_sum
        s_sum = new_s

        new_log = log_sum + log_term
        if abs(log_sum) >= abs(log_term):
            log_comp += (log_sum - new_log) + log_term
        else:
            log_comp += (log_term - new_log) + log_sum
        log_sum = new_log

    S = math.fsum((s_sum, s_comp))
    log_sum = math.fsum((log_sum, log_comp))
    if S <= 0.0:
        return float("-inf")
    return float(n * (2.0 * math.log(max_abs) + math.log(S / n)) + log_sum)
