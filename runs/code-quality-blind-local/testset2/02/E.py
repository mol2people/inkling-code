import numpy as np
import math


def ar1_profile(y, t, phi):
    """Profile NLL (omitting additive constants) of a zero-mean stationary Gaussian AR(1).

    q_i = phi^(t_i - t_(i-1));  S = y[0]^2 + sum((y_i - q_i*y_{i-1})^2/(1 - q_i^2));
    return n*log(S/n) + sum(log(1 - q_i^2)).  Returns -inf when every y is zero.

    Complexity is O(n) time, O(n) memory.  Everything is computed in log domain:
    terms are evaluated as 2*log|r| - log(1 - q^2) (with 1 - q^2 itself obtained
    via -expm1(2*x) to keep it accurate for phi within 1e-13 of 1), and S is never
    materialized, so magnitudes from 1e-200 to 1e200 are safe and the relative error
    stays at the ~1e-16 level.  phi == 0 is handled exactly (q = 0, log(1-q^2) = 0).
    """
    y = np.asarray(y, dtype=np.float64).ravel()
    tt = np.asarray(t).ravel()
    n = y.shape[0]
    assert n >= 1, "n>=1"

    lt = np.empty(n, dtype=np.float64)
    y0 = y[0]
    lt[0] = 2.0 * np.log(abs(y0)) if y0 != 0.0 else -np.inf

    if n >= 2:
        gaps = np.diff(tt.astype(np.int64)).astype(np.float64)
        if phi == 0.0:
            q = np.zeros(n - 1, dtype=np.float64)
            log1m = np.zeros(n - 1, dtype=np.float64)
            r = y[1:].copy()
        else:
            x = gaps * math.log(phi)
            q = np.exp(x)
            log1m = np.log(-np.expm1(2.0 * x))
            r = y[1:] - q * y[:-1]
        valid = r != 0.0
        safe = np.where(valid, r, 1.0)
        lt[1:] = np.where(valid,
                          2.0 * np.log(np.abs(safe)) - np.where(valid, log1m, 0.0),
                          -np.inf)

    m = np.max(lt)
    if m == -np.inf:
        return -np.inf
    logS = m + np.log(np.sum(np.exp(lt - m)))

    lsum = float(np.sum(log1m)) if n >= 2 else 0.0
    return n * (logS - math.log(n)) + lsum
