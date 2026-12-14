<!-- profile=sonnet55_low qid=8 wall=10 completion_tokens=500 rounds=1 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:40:08Z -->

<!-- tool transcript (not submitted) -->
Sort finite clipped p (stable); BH = reverse cumulative min of m p/r, Holm = cumulative max of (m-r+1)p, both capped at 1, scattered back. Ties get equal values (reverse cummin / forward cummax propagate across tie groups). Verified against explicit min/max reference (including ties, NaN, inf, out-of-range p), contiguous/transposed/strided views, empty, all-NaN, 0-d input.

<!-- answer -->
import numpy as np

def adjust_pvalues(p):
    p = np.asarray(p, dtype=float)
    bh = np.full(p.shape, np.nan)
    holm = np.full(p.shape, np.nan)
    finite = np.isfinite(p)
    m = int(finite.sum())
    if m == 0:
        return bh, holm
    v = np.clip(p[finite], 0.0, 1.0)
    order = np.argsort(v, kind='stable')
    s = v[order]
    r = np.arange(1, m + 1)
    b = np.minimum.accumulate((m * s / r)[::-1])[::-1]
    h = np.maximum.accumulate((m - r + 1) * s)
    bo = np.empty(m)
    ho = np.empty(m)
    bo[order] = np.minimum(b, 1.0)
    ho[order] = np.minimum(h, 1.0)
    bh[finite] = bo
    holm[finite] = ho
    return bh, holm
