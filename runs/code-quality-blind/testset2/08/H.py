import numpy as np


def adjust_pvalues(p):
    """Benjamini-Hochberg and Holm adjusted p-values with the shape of p.
    Non-finite entries are ignored and stay NaN in both outputs; finite
    values are clipped to [0,1]; BH is the step-up minimum
    min_{r'>=r} m p_(r')/r' and Holm the step-down maximum
    max_{r'<=r} (m-r'+1) p_(r'), each capped at 1, with ties sharing values."""
    p = np.asarray(p, dtype=float)
    out_bh = np.full(p.shape, np.nan)
    out_holm = np.full(p.shape, np.nan)
    flat_p = p.ravel()
    mask = np.isfinite(flat_p)
    m = int(mask.sum())
    if m == 0:
        return out_bh, out_holm
    pos = np.flatnonzero(mask)
    vals = np.clip(flat_p[pos], 0.0, 1.0)
    order = np.argsort(vals, kind='stable')
    sv = vals[order]
    r = np.arange(1, m + 1, dtype=float)
    bh = np.minimum.accumulate((m * sv / r)[::-1])[::-1]
    holm = np.maximum.accumulate((m - r + 1.0) * sv)
    bh = np.minimum(bh, 1.0)
    holm = np.minimum(holm, 1.0)
    orig = pos[order]
    of = out_bh.ravel()
    hf = out_holm.ravel()
    of[orig] = bh
    hf[orig] = holm
    return out_bh, out_holm