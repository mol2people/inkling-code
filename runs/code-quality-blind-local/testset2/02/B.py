import numpy as np

def ar1_profile(y, t, phi):
    """Profile negative log likelihood of a zero-mean stationary Gaussian AR(1).

    Correct up to additive constants: n*log(S/n) + sum log(1 - q_i^2), where
    q_i = phi^(t_i - t_{i-1}) and
    S = y_0^2 + sum_{i>=1} (y_i - q_i*y_{i-1})^2 / (1 - q_i^2).
    Returns -inf when every y is zero.

    Computed in log-space (log-sum-exp over the per-term log values) so that
    magnitudes from 1e-200 to 1e200 are handled without overflow; q is formed
    as exp(gap*log(phi)) and 1 - q^2 as -expm1(2*gap*log(phi)) so phi within
    1e-13 of 1 is accurate to ~1e-16 relative. Cost is O(n).
    """
    y = np.asarray(y, dtype=float)
    t = np.asarray(t, dtype=np.int64)
    n = y.size
    with np.errstate(divide='ignore'):
        logphi = np.log(phi)  # phi == 0 -> -inf
        terms = np.empty(n, dtype=float)
        terms[0] = 2.0 * np.log(abs(y[0])) if y[0] != 0.0 else -np.inf
        sum_log_den = 0.0
        for i in range(1, n):
            gap = t[i] - t[i - 1]
            log_q = gap * logphi
            q = np.exp(log_q)  # exp(-inf) = 0 for phi == 0
            diff = y[i] - q * y[i - 1]
            den = -np.expm1(2.0 * log_q)  # 1 - q^2, accurate for |q| -> 1
            sum_log_den += np.log(den)
            if diff != 0.0:
                terms[i] = 2.0 * np.log(abs(diff)) - np.log(den)
            else:
                terms[i] = -np.inf
        max_t = np.max(terms)
        if not np.isfinite(max_t) or max_t == -np.inf:
            return -np.inf
        S_log = max_t + np.log(np.sum(np.exp(terms - max_t)))
        return n * (S_log - np.log(n)) + sum_log_den
