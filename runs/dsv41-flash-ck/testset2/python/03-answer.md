<!-- profile=dsv41-flash-ck qid=3 wall=210 completion_tokens=300 rounds=3 execs=2 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:31:40Z -->

<!-- tool transcript (not submitted) -->
```
Read prompt. Validated 1-D equal-length point vectors and 2-D bootstrap matrices with identical
shape (nb, m), m equal to point length, raising ValueError otherwise. Kept finite point columns,
kept rows with any finite value in each matrix, formed A-B on kept rows/columns, and computed
type-7 percentiles per column over finite values manually to avoid all-NaN warnings.
Tested NaN columns/rows, empty row/column survival, validation errors, Fortran-ordered inputs,
warnings-as-errors, and input preservation.
```

<!-- answer -->
import numpy as np


def paired_diff(point_a, point_b, A, B):
    """Paired bootstrap differences with type-7 2.5/97.5% interval bounds.

    Complexity: O(nb m) time and O(nb m) memory for the retained difference block.
    All-NaN columns yield NaN bounds without warnings and inputs are preserved.
    """
    pa = np.asarray(point_a, dtype=np.float64)
    pb = np.asarray(point_b, dtype=np.float64)
    a = np.asarray(A, dtype=np.float64)
    b = np.asarray(B, dtype=np.float64)
    if pa.ndim != 1 or pb.ndim != 1 or pa.size != pb.size:
        raise ValueError("point vectors must be 1-D and equal length")
    m = pa.size
    if a.ndim != 2 or b.ndim != 2 or a.shape != b.shape or a.shape[1] != m:
        raise ValueError("bootstrap matrices must be 2-D with shape (nb, m)")
    keep = np.isfinite(pa) & np.isfinite(pb)
    diff = (pa - pb)[keep]
    if diff.size == 0:
        return diff, np.full(0, np.nan), np.full(0, np.nan), 0
    rows = np.any(np.isfinite(a), axis=1) & np.any(np.isfinite(b), axis=1)
    nb = int(np.count_nonzero(rows))
    lo = np.full(diff.size, np.nan, dtype=np.float64)
    hi = np.full(diff.size, np.nan, dtype=np.float64)
    if nb == 0:
        return diff, lo, hi, 0
    D = a[np.ix_(rows, keep)] - b[np.ix_(rows, keep)]
    for j in range(diff.size):
        col = D[:, j]
        col = col[np.isfinite(col)]
        if col.size:
            lo[j] = np.percentile(col, 2.5, method="linear")
            hi[j] = np.percentile(col, 97.5, method="linear")
    return diff, lo, hi, nb
