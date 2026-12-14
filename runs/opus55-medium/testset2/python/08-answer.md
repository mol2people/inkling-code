<!-- profile=opus55-medium qid=8 wall=20 completion_tokens=1200 rounds=3 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:48:58Z -->

<!-- tool transcript (not submitted) -->
Flatten (copy if noncontiguous), finite mask, clip to [0,1], stable argsort; BH = reverse cumulative min of m p/r capped at 1; Holm = cumulative max of (m-r+1)p capped at 1; scatter back, NaN elsewhere. Ties equal automatically (monotone rounding argument) and verified. Tested vs independent brute-force definitions (exact match) with NaN, inf, >1, <0, triple tie; 2-D strided input; empty; all non-finite.

<!-- answer -->
import numpy as np

def adjust_pvalues(p):
    p = np.asarray(p, dtype=float)
    bh = np.full(p.shape, np.nan)
    holm = np.full(p.shape, np.nan)
    flat = p.reshape(-1)
    fin = np.flatnonzero(np.isfinite(flat))
    m = fin.size
    if m == 0:
        return bh, holm
    v = np.clip(flat[fin], 0.0, 1.0)
    o = np.argsort(v, kind='stable')
    s = v[o]
    r = np.arange(1, m + 1, dtype=float)
    b = np.minimum(np.minimum.accumulate((m * s / r)[::-1])[::-1], 1.0)
    h = np.minimum(np.maximum.accumulate((m - r + 1) * s), 1.0)
    bf = np.full(flat.shape, np.nan)
    hf = np.full(flat.shape, np.nan)
    bf[fin[o]] = b
    hf[fin[o]] = h
    return bf.reshape(p.shape), hf.reshape(p.shape)
