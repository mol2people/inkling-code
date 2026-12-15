import numpy as np


def supplier_weight(dates, s, e):
    """Noise-ratio weight for supplier deltas over consecutive aligned dates.

    Aligns dates/s/e (broadcast), keeps finite s/e indices (at least 6 required),
    restricts to consecutive kept-date gaps in [1,3] (at least 5 required), then
    forms ds=delta_s/sqrt(dt), de=delta_e/sqrt(dt), dp=de-ds and returns
    clip(Cov(de,dp)/Var(dp), 0, 1) with ddof=1, NaN otherwise.
    Complexity: O(n) time, O(n) temporary storage; inputs are not modified.
    """
    d = np.asarray(dates)
    sv = np.asarray(s, dtype=float)
    ev = np.asarray(e, dtype=float)
    d, sv, ev = np.broadcast_arrays(d, sv, ev)
    d = np.array(d)  # avoid mutating broadcasted read-only views
    sv = np.array(sv)
    ev = np.array(ev)
    mask = np.isfinite(sv) & np.isfinite(ev)
    dk = d[mask].astype(float)
    sk = sv[mask]
    ek = ev[mask]
    if dk.shape[0] < 6:
        return float("nan")
    dt = np.diff(dk)
    gap = (dt >= 1) & (dt <= 3)
    if np.count_nonzero(gap) < 5:
        return float("nan")
    scale = np.sqrt(dt[gap])
    ds = np.diff(sk)[gap] / scale
    de = np.diff(ek)[gap] / scale
    dp = de - ds
    denom = np.var(dp, ddof=1)
    if not np.isfinite(denom) or denom <= 1e-10:
        return float("nan")
    m = dp.shape[0]
    num = np.sum((de - de.mean()) * (dp - dp.mean())) / (m - 1)
    if not np.isfinite(num):
        return float("nan")
    return float(np.clip(num / denom, 0.0, 1.0))
