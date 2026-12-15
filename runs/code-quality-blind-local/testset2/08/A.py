import numpy as np


def adjust_pvalues(p):
    """Benjamini-Hochberg and Holm adjusted p-values.

    Returns two float64 arrays with the same shape as `p`. Non-finite entries
    are left as NaN in both outputs; finite entries are clipped to [0, 1] and
    adjusted over the m finite values.

    Complexity: O(m log m) time and O(m) extra memory (m = number of finite
    entries), dominated by the sort. All arithmetic uses double precision
    (float64); ties in the sorted p-values receive identical adjusted values
    because the cumulative min/max is taken over the sorted ranks. The input
    array is not modified, and non-contiguous inputs are supported via masked
    fancy indexing.
    """
    p = np.asarray(p, dtype=np.float64)
    finite = np.isfinite(p)
    m = int(np.count_nonzero(finite))

    bh = np.full(p.shape, np.nan, dtype=np.float64)
    holm = np.full(p.shape, np.nan, dtype=np.float64)
    if m == 0:
        return bh, holm

    vals = np.clip(p[finite], 0.0, 1.0)
    order = np.argsort(vals, kind="stable")
    s = vals[order]
    ranks = np.arange(1, m + 1, dtype=np.float64)

    # BH: min_{r' >= r} m * p_(r') / r'  -> cumulative min from largest rank down
    bh_sorted = m * s / ranks
    bh_sorted = np.minimum.accumulate(bh_sorted[::-1])[::-1]
    np.minimum(bh_sorted, 1.0, out=bh_sorted)

    # Holm: max_{r' <= r} (m - r' + 1) * p_(r')  -> cumulative max from smallest rank up
    holm_sorted = np.maximum.accumulate((m - ranks + 1.0) * s)
    np.minimum(holm_sorted, 1.0, out=holm_sorted)

    # Map sorted results back to the original finite positions
    rb = np.empty(m, dtype=np.float64)
    rh = np.empty(m, dtype=np.float64)
    rb[order] = bh_sorted
    rh[order] = holm_sorted
    bh[finite] = rb
    holm[finite] = rh
    return bh, holm
