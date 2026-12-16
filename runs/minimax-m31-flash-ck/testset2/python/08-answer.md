<!-- profile=minimax-m31-flash-ck qid=8 ts=2026-12-16T00:52:49+01:00 -->
<!-- answer -->
import numpy as np


def adjust_pvalues(p):
    """Benjamini-Hochberg and Holm adjusted p-values.

    Non-finite entries are ignored and stay NaN in both outputs; finite values
    are clipped to [0, 1] and m counts them.  With p_(1) <= ... <= p_(m) the
    BH adjustment is min_{r'>=r} (m p_(r') / r') and the Holm adjustment is
    max_{r'<=r} ((m - r' + 1) p_(r')), each capped at 1 and returned in the
    original order; tied values receive equal adjusted values.

    The scan over the sorted values is O(m log m) time and O(m) memory; empty
    or all-NaN input returns NaN arrays and non-contiguous input is accepted.
    """
    arr = np.asarray(p, dtype=np.float64)
    shape = arr.shape
    flat = arr.reshape(-1) if arr.flags['C_CONTIGUOUS'] else arr.ravel()

    out_bh = np.full(flat.shape, np.nan, dtype=np.float64)
    out_holm = np.full(flat.shape, np.nan, dtype=np.float64)

    idx = np.flatnonzero(np.isfinite(flat))
    m = idx.size
    if m:
        vals = np.clip(flat[idx], 0.0, 1.0)
        order = np.argsort(vals, kind='stable')
        sv = vals[order]
        ranks = np.arange(1, m + 1, dtype=np.float64)
        bh = np.minimum.accumulate((m * sv / ranks)[::-1])[::-1]
        holm = np.maximum.accumulate((m - ranks + 1.0) * sv)
        bh = np.minimum(bh, 1.0)
        holm = np.minimum(holm, 1.0)
        target = idx[order]
        out_bh[target] = bh
        out_holm[target] = holm

    return out_bh.reshape(shape), out_holm.reshape(shape)
