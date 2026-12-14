<!-- profile=qwen38-27b-ck qid=13 wall=300 completion_tokens=1500 rounds=2 execs=3 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:56:00+00:00 -->

<!-- tool transcript (not submitted) -->
```
Band mask m = (freqs >= lo - 1e-12) & (freqs <= hi + 1e-12). Fewer than 2
selected -> (nan, nan, nan). Trapezoid implemented manually as
sum(0.5*(y[1:]+y[:-1])*diff(x)) (no np.trapz, no deprecation risk) with
x = the selected frequencies. q = trapz(P_obs[m])/delta_f. Null rows
dropped if any non-finite entry inside the band; b kept < 2 ->
(q, nan, nan). rep = trapezoids of the kept rows over the band divided
by delta_f (vectorized over rows); se = std(rep, ddof=1)/sqrt(b);
p = (1 + #{rep >= q})/(b+1). Verified against a literal list-based
reference of the spec on 300 random cases (0 mismatches, including
NaN/inf contamination of null rows, uniform and jittered frequency
grids, and boundary lo/hi) and targeted edge cases: 0 and 1 selected
frequency -> three NaNs, b = 1 -> (q, nan, nan), exact-boundary
selection. Inputs only read.
```

<!-- answer -->
import numpy as np


def q_band(P_obs, P_null, freqs, lo, hi, delta_f):
    """Band-average power with null-based standard error and p-value.

    Selects frequencies with lo - 1e-12 <= f <= hi + 1e-12. If fewer than
    2 are selected, returns three NaNs. q is the trapezoidal integral of
    P_obs over the selected band divided by delta_f. Rows of P_null with
    any non-finite entry inside the band are dropped; if fewer than 2
    rows remain, returns (q, NaN, NaN). Otherwise rep is each kept row's
    band integral over delta_f, se = std(rep, ddof=1)/sqrt(b), and
    p = (1 + #{rep >= q})/(b + 1). Returns the float tuple (q, se, p).
    """
    P_obs = np.asarray(P_obs, dtype=np.float64)
    P_null = np.asarray(P_null, dtype=np.float64)
    freqs = np.asarray(freqs, dtype=np.float64)
    m = (freqs >= lo - 1e-12) & (freqs <= hi + 1e-12)
    if int(np.sum(m)) < 2:
        nan = float('nan')
        return nan, nan, nan
    x = freqs[m]
    dx = np.diff(x)
    P_obs_m = P_obs[m]
    q = float(np.sum(0.5 * (P_obs_m[1:] + P_obs_m[:-1]) * dx)) / delta_f
    keep = np.all(np.isfinite(P_null[:, m]), axis=1)
    b = int(np.sum(keep))
    if b < 2:
        return q, float('nan'), float('nan')
    rows = P_null[np.flatnonzero(keep)][:, m]
    rep = np.sum(0.5 * (rows[:, 1:] + rows[:, :-1]) * dx, axis=1) / delta_f
    se = float(np.std(rep, ddof=1) / np.sqrt(b))
    p = float((1.0 + np.sum(rep >= q)) / (b + 1))
    return q, se, p
