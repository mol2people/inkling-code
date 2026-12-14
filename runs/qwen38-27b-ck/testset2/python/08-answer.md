<!-- profile=qwen38-27b-ck qid=8 wall=240 completion_tokens=1800 rounds=1 execs=2 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T01:34:00+00:00 -->

<!-- tool transcript (not submitted) -->
```
finite mask; clip to [0,1]; m = count finite; stable argsort of the finite
values. BH rank r (1-based) = running minimum over r'>=r of m*p_(r')/r'
(accumulate on the reversed array), Holm = running maximum over r'<=r of
(m-r'+1)*p_(r'), each capped at 1; scatter back through the inverse
permutation. Ties are contiguous in the sort and provably receive equal
adjusted values under the running min/max (verified explicitly). Verified vs
an independent per-rank Python reference on 30 random shaped inputs with
negatives, >1, NaN/inf, injected ties; empty/all-NaN give NaN arrays;
non-contiguous input supported; BH monotone in sorted order.
```

<!-- answer -->
import numpy as np

def adjust_pvalues(p):
    """Benjamini-Hochberg and Holm adjusted p-values.

    Non-finite entries are ignored (NaN in both outputs at the same
    positions); finite p are clipped to [0, 1] and m counts the finite
    entries. With p_(1) <= ... <= p_(m), BH at rank r is
    min_{r' >= r} m*p_(r')/r' and Holm is max_{r' <= r} (m-r'+1)*p_(r'),
    each capped at 1 and assigned back to the original positions; tied p
    values receive equal adjusted values. Empty or all-NaN input returns
    arrays of NaNs.
    """
    p = np.asarray(p, dtype=np.float64)
    out_bh = np.full(p.shape, np.nan)
    out_holm = np.full(p.shape, np.nan)
    fin = np.isfinite(p)
    if fin.any():
        vals = np.clip(p[fin], 0.0, 1.0)
        m = vals.size
        order = np.argsort(vals, kind='stable')
        sv = vals[order]
        r = np.arange(1, m + 1)
        bh = np.minimum.accumulate((m * sv / r)[::-1])[::-1]
        bh = np.minimum(bh, 1.0)
        holm = np.maximum.accumulate((m - r + 1) * sv)
        holm = np.minimum(holm, 1.0)
        bh_back = np.empty(m)
        bh_back[order] = bh
        holm_back = np.empty(m)
        holm_back[order] = holm
        out_bh[fin] = bh_back
        out_holm[fin] = holm_back
    return out_bh, out_holm
