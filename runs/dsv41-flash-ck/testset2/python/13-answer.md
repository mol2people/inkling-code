<!-- profile=dsv41-flash-ck qid=13 wall=165 completion_tokens=260 rounds=2 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:28:40Z -->

<!-- tool transcript (not submitted) -->
```
Read prompt. Selected frequencies within [lo-1e-12, hi+1e-12]; returned three NaNs if fewer
than 2. Computed q = np.trapezoid(P_obs[sel], freqs[sel])/delta_f; dropped P_null rows with
any non-finite value in the band; returned (q, NaN, NaN) if fewer than 2 rows remain;
otherwise computed row integrals / delta_f, se = std(ddof=1)/sqrt(b) and
p = (1 + #{rep >= q})/(b+1). Tested reference values, NaN/inf rows, boundary tolerance,
insufficient frequencies/rows, warnings-as-errors, and input preservation.
```

<!-- answer -->
import numpy as np


def q_band(P_obs, P_null, freqs, lo, hi, delta_f):
    """Band-integrated contrast q with bootstrap SE and upper-tail p-value.

    Complexity: O(m + b_rep m) time and O(b_rep m) memory for the selected band block.
    Inputs are preserved and fewer than two frequencies or usable rows yield NaNs.
    """
    P_obs = np.asarray(P_obs, dtype=np.float64)
    P_null = np.asarray(P_null, dtype=np.float64)
    freqs = np.asarray(freqs, dtype=np.float64)
    delta_f = float(delta_f)
    sel = (freqs >= lo - 1e-12) & (freqs <= hi + 1e-12)
    if int(np.count_nonzero(sel)) < 2:
        return (np.nan, np.nan, np.nan)
    fb = freqs[sel]
    q = float(np.trapezoid(P_obs[sel], fb) / delta_f)
    sub = P_null[:, sel]
    ok_rows = np.all(np.isfinite(sub), axis=1)
    b = int(np.count_nonzero(ok_rows))
    if b < 2:
        return (q, np.nan, np.nan)
    rep = np.trapezoid(sub[ok_rows], fb, axis=1) / delta_f
    se = float(np.std(rep, ddof=1) / np.sqrt(b))
    p = float((1.0 + np.count_nonzero(rep >= q)) / (b + 1.0))
    return (q, se, p)
