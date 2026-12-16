<!-- profile=gpt-oss-120b-ck qid=2 ts=2026-12-16T15:07:00 -->
<!-- answer -->
import numpy as np

def ar1_profile(y: np.ndarray, t: np.ndarray, phi: float):
    """Profile negative log‑likelihood for a zero‑mean AR(1) model.
    Returns -inf when all y are zero.
    """
    y = np.asarray(y, dtype=np.float64)
    t = np.asarray(t, dtype=np.int64)
    if y.size == 0:
        return np.nan
    if np.all(y == 0):
        return -np.inf
    n = y.size
    if n == 1:
        S = y[0] ** 2
        return n * np.log(S / n)
    gaps = np.diff(t).astype(np.float64)
    # compute q_i = phi ** gap_i safely
    log_phi = np.log(phi) if phi > 0 else -np.inf
    q = np.exp(gaps * log_phi)
    one_minus_q2 = 1.0 - q ** 2
    # avoid division by zero due to rounding
    one_minus_q2 = np.clip(one_minus_q2, 1e-30, None)
    resid = y[1:] - q * y[:-1]
    S = y[0] ** 2 + np.sum((resid ** 2) / one_minus_q2)
    sum_log = np.sum(np.log1p(-q ** 2))  # log(1 - q^2)
    return n * np.log(S / n) + sum_log
