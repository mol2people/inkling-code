<!-- profile=glm53-flash-ck qid=12 wall=300 completion_tokens=450 rounds=2 execs=3 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:27:35Z -->

<!-- tool transcript (not submitted) -->
Kept indices where both s and e are finite (>= 6 required); consecutive kept-date gaps dt in 1..3 selected (>= 5 required); ds, de = delta/sqrt(dt) on those gaps, dp = de - ds; denom = sample variance of dp (ddof=1), NaN when non-finite or <= 1e-10; num = sample covariance of de and dp; returns clip(num/denom, 0, 1) or NaN. Caught and fixed a real bug where the deltas were diffed over all points instead of the kept ones (index mismatch). Verified against an independent numpy cov/var reference over 300 random trials with injected NaNs, plus degenerate cases: too few points, all gaps out of range, zero variance dp, and deterministic relations hitting the clips.

<!-- answer -->
import numpy as np


def supplier_weight(dates, s, e):
    """Noise-ratio weight: slope of de on dp = de - ds over consecutive kept
    gaps dt in 1..3 with scale sqrt(dt), i.e. cov(de, dp)/var(dp) with
    ddof=1, clipped to [0, 1]. Returns NaN when fewer than 6 kept points,
    fewer than 5 valid gaps, or a non-finite/<=1e-10 denominator or
    non-finite numerator."""
    d = np.asarray(dates, dtype=float).ravel()
    sv = np.asarray(s, dtype=float).ravel()
    ev = np.asarray(e, dtype=float).ravel()
    n = min(d.size, sv.size, ev.size)
    d, sv, ev = d[:n], sv[:n], ev[:n]
    keep = np.isfinite(sv) & np.isfinite(ev)
    if keep.sum() < 6:
        return np.nan
    dk = d[keep]
    dt = np.diff(dk)
    sel = (dt >= 1) & (dt <= 3)
    if sel.sum() < 5:
        return np.nan
    scale = np.sqrt(dt[sel])
    ds = np.diff(sv[keep])[sel] / scale
    de = np.diff(ev[keep])[sel] / scale
    dp = de - ds
    k = dp.size
    dpc = dp - dp.mean()
    dec = de - de.mean()
    denom = (dpc @ dpc) / (k - 1)
    if not np.isfinite(denom) or denom <= 1e-10:
        return np.nan
    num = (dec @ dpc) / (k - 1)
    if not np.isfinite(num):
        return np.nan
    return float(np.clip(num / denom, 0.0, 1.0))
