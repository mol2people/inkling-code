<!-- profile=dsv41-flash-ck qid=12 wall=185 completion_tokens=280 rounds=2 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:28:24Z -->

<!-- tool transcript (not submitted) -->
```
Read prompt. Kept indices with finite s and e, required >=6 points, selected consecutive kept
gaps dt in [1,3] requiring >=5, scaled differences by sqrt(dt), formed dp = de - ds, denom =
np.var(dp, ddof=1) (NaN if non-finite or <=1e-10), num = ddof=1 covariance of de and dp
(NaN if non-finite), returned clip(num/denom, 0, 1). Verified against a manual loop version,
insufficient points/gaps, tiny denom, clipping, and input preservation.
```

<!-- answer -->
import numpy as np


def supplier_weight(dates, s, e):
    """Noise-ratio weight from consecutive kept points with date gaps 1..3.

    Complexity: O(n + g) time and O(g) memory for the g qualifying gaps.
    Returns NaN when prerequisites fail or variance is non-finite or <= 1e-10.
    """
    dates = np.asarray(dates, dtype=np.float64)
    s = np.asarray(s, dtype=np.float64)
    e = np.asarray(e, dtype=np.float64)
    keep = np.isfinite(s) & np.isfinite(e)
    if int(np.count_nonzero(keep)) < 6:
        return np.nan
    d = dates[keep]
    sv = s[keep]
    ev = e[keep]
    dt = np.diff(d)
    ok = (dt >= 1.0) & (dt <= 3.0)
    if int(np.count_nonzero(ok)) < 5:
        return np.nan
    dt = dt[ok]
    delta_s = np.diff(sv)[ok]
    delta_e = np.diff(ev)[ok]
    scale = np.sqrt(dt)
    ds = delta_s / scale
    de = delta_e / scale
    dp = de - ds
    denom = float(np.var(dp, ddof=1))
    if not np.isfinite(denom) or denom <= 1e-10:
        return np.nan
    g = dp.size
    num = float(np.sum((de - np.mean(de)) * (dp - np.mean(dp))) / (g - 1))
    if not np.isfinite(num):
        return np.nan
    return float(np.clip(num / denom, 0.0, 1.0))
