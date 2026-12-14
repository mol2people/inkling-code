<!-- profile=glm53-flash-ck qid=3 wall=300 completion_tokens=500 rounds=1 execs=2 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:21:56Z -->

<!-- tool transcript (not submitted) -->
Validates shapes (1-D equal-length points, 2-D identical (nb, m) matrices) with ValueError. Column mask on both point values finite; row mask on at least one finite value in each matrix row. Subtable formed with np.ix_ on kept rows/columns; bounds are numpy type-7 nanpercentiles (2.5 / 97.5) down each column, wrapped in catch_warnings so an all-NaN column stays NaN without emitting a RuntimeWarning. Empty row or column survival returns 0 kept rows and NaN bounds of len(diff). Verified against plain percentile references, injected NaN/inf in points and matrices, an all-NaN kept column, both empty branches (run with warnings-as-errors) and five ValueError cases.

<!-- answer -->
import warnings

import numpy as np


def paired_diff(point_a, point_b, A, B):
    """Paired bootstrap difference intervals. Raises ValueError unless both
    point vectors are 1-D and equal-length and both matrices are 2-D with the
    identical shape (nb, m). Columns kept where both point values are finite;
    rows kept with at least one finite value in A and one in B. Bounds are the
    type-7 2.5% / 97.5% percentiles of A - B down each kept column, ignoring
    NaN; returns (diff, lo, hi, nb_kept)."""
    pa = np.asarray(point_a, dtype=float)
    pb = np.asarray(point_b, dtype=float)
    Am = np.asarray(A, dtype=float)
    Bm = np.asarray(B, dtype=float)
    if pa.ndim != 1 or pb.ndim != 1 or pa.shape[0] != pb.shape[0]:
        raise ValueError("point vectors must be 1-D and equal length")
    m = pa.shape[0]
    if Am.ndim != 2 or Bm.ndim != 2 or Am.shape != Bm.shape or Am.shape[1] != m:
        raise ValueError("matrices must be 2-D with shape (nb, m)")
    cols = np.isfinite(pa) & np.isfinite(pb)
    diff = (pa - pb)[cols]
    rows = np.any(np.isfinite(Am), axis=1) & np.any(np.isfinite(Bm), axis=1)
    if not cols.any() or not rows.any():
        k = diff.size
        return diff, np.full(k, np.nan), np.full(k, np.nan), 0
    sub = Am[np.ix_(rows, cols)] - Bm[np.ix_(rows, cols)]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        lo = np.nanpercentile(sub, 2.5, axis=0)
        hi = np.nanpercentile(sub, 97.5, axis=0)
    return diff, lo, hi, int(rows.sum())
