<!-- profile=inkling-pi qid=3 wall=130.1s completion_tokens=8605 rounds=7 execs=6 mode=agentic repl=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T05:54:08 -->
<!-- tool transcript (not submitted) -->
```
>>> import numpy as np
print(np.__version__)
try:
    import scipy; print('scipy', scipy.__version__)
except ImportError:
    print('no scipy')
2.5.5
no scipy

>>> def paired_diff(point_a, point_b, A, B):
    pa = np.asarray(point_a, dtype=float)
    pb = np.asarray(point_b, dtype=float)
    A = np.asarray(A, dtype=float)
    B = np.asarray(B, dtype=float)

    if pa.ndim != 1 or pb.ndim != 1:
        raise ValueError("point vectors must be 1-D")
    if pa.shape[0] != pb.shape[0]:
        raise ValueError("point vectors must have equal length")
    m = pa.shape[0]
    if A.ndim != 2 or B.ndim != 2:
        raise ValueError("matrices must be 2-D")
    if A.shape != B.shape:
        raise ValueError("matrices must have identical shape")
    if A.shape[1] != m:
        raise ValueError("matrices must have m columns")

    # kept columns: both points finite
    keep_cols = np.isfinite(pa) & np.isfinite(pb)
    diff = (pa[keep_cols] - pb[keep_cols])

    # kept rows: >=1 finite in A AND >=1 finite in B
    keep_rows = np.isfinite(A).any(axis=1) & np.isfinite(B).any(axis=1)
    n_rows = int(keep_rows.sum())

    nb = A.shape[0]
    C = (A[keep_rows][:, keep_cols] - B[keep_rows][:, keep_cols])

    lower = np.full(C.shape[1], np.nan)
    upper = np.full(C.shape[1], np.nan)

    for j in range(C.shape[1]):
        v = C[:, j]
        v = v[np.isfinite(v)]
        n = v.size
        if n == 0:
            continue
        v = np.sort(v)
        for p, out in ((0.025, lower), (0.975, upper)):
            h = (n - 1) * p
            i = np.floor(h).astype(int) if False else int(np.floor(h))
            f = h - i
            j_hi = i + 1 if i < n - 1 else n - 1
            out[j] = v[i] * (1.0 - f) + v[j_hi] * f

    return lower, upper, n_rows
(no output)
>>> def paired_diff(point_a, point_b, A, B):
    pa = np.asarray(point_a, dtype=float)
    pb = np.asarray(point_b, dtype=float)
    A = np.asarray(A, dtype=float)
    B = np.asarray(B, dtype=float)

    if pa.ndim != 1 or pb.ndim != 1:
        raise ValueError("point vectors must be 1-D")
    if pa.shape[0] != pb.shape[0]:
        raise ValueError("point vectors must have equal length")
    m = pa.shape[0]
    if A.ndim != 2 or B.ndim != 2:
        raise ValueError("matrices must be 2-D")
    if A.shape != B.shape:
        raise ValueError("matrices must have identical shape")
    if A.shape[1] != m:
        raise ValueError("matrix has wrong number of columns")

    keep_cols = np.isfinite(pa) & np.isfinite(pb)
    diff = pa[keep_cols] - pb[keep_cols]

    keep_rows = np.isfinite(A).any(axis=1) & np.isfinite(B).any(axis=1)
    n_rows = int(keep_rows.sum())

    nd = diff.shape[0]
    lower = np.full(nd, np.nan)
    upper = np.full(nd, np.nan)

    if n_rows == 0 or nd == 0:
        return lower, upper, 0

    A_k = A[keep_rows][:, keep_cols]
    B_k = B[keep_rows][:, keep_cols]
    C = A_k - B_k

    for j in range(nd):
        v = C[:, j]
        v = v[np.isfinite(v)]
        n = v.size
        if n == 0:
            continue
        v = np.sort(v)
        for p, out in ((0.025, lower), (0.975, upper)):
            h = (n - 1) * p
            i = int(np.floor(h))
            f = h - i
            hi = i + 1 if i < n - 1 else n - 1
            out[j] = v[i] * (1.0 - f) + v[hi] * f
    return lower, upper, n_rows
(no output)
>>> rng = np.random.default_rng(0)
for trial in range(50):
    nb = rng.integers(0, 60)
    m = rng.integers(1, 12)
    pa = rng.normal(size=m)
    pb = rng.normal(size=m)
    # random nonfinite
    pa[rng.random(m) < 0.3] = np.nan
    pb[rng.random(m) < 0.3] = np.nan
    A = rng.normal(size=(nb, m))
    B = rng.normal(size=(nb, m))
    A[rng.random(nb * m) < 0.2] = np.nan
    B[rng.random(nb * m) < 0.2] = np.nan
    # make rows fully NaN etc.
    if nb:
        pass
    low, up, nr = paired_diff(pa, pb, A, B)
    keep_cols = np.isfinite(pa) & np.isfinite(pb)
    diff = pa[keep_cols] - pb[keep_cols]
    keep_rows = np.isfinite(A).any(axis=1) & np.isfinite(B).any(axis=1)
    assert len(low) == len(diff) and len(up) == len(diff)
    assert nr == (int(keep_rows.sum()) if keep_rows.sum() > 0 and len(diff) > 0 else 0)
    if nr and len(diff):
        C = (A[keep_rows][:, keep_cols] - B[keep_rows][:, keep_cols])
        for j in range(C.shape[1]):
            v = C[:, j]
            v = v[np.isfinite(v)]
            if v.size == 0:
                assert np.isnan(low[j]) and np.isnan(up[j])
            else:
                assert np.isclose(low[j], np.nanpercentile(v, 2.5)), (trial, j)
                assert np.isclose(up[j], np.nanpercentile(v, 97.5)), (trial, j)
print("all trials passed")
Traceback (most recent call last):
  File "/Users/bulat/Documents/inkling-code/repl_worker.py", line 37, in run
    exec(compile(ast.Module(body=head, type_ignores=[]),
  File "<repl>", line 12, in <module>
IndexError: boolean index did not match indexed array along axis 0; size of axis is 51 but size of corresponding boolean axis is 408

[error raised]
>>> rng = np.random.default_rng(0)
for trial in range(200):
    nb = rng.integers(0, 60)
    m = rng.integers(1, 12)
    pa = rng.normal(size=m)
    pb = rng.normal(size=m)
    pa[rng.random(m) < 0.3] = np.nan
    pb[rng.random(m) < 0.3] = np.nan
    A = rng.normal(size=(nb, m))
    B = rng.normal(size=(nb, m))
    if nb:
        A.flat[rng.random(nb * m) < 0.2] = np.nan
        B.flat[rng.random(nb * m) < 0.2] = np.nan
    low, up, nr = paired_diff(pa, pb, A, B)
    keep_cols = np.isfinite(pa) & np.isfinite(pb)
    diff = pa[keep_cols] - pb[keep_cols]
    keep_rows = np.isfinite(A).any(axis=1) & np.isfinite(B).any(axis=1)
    assert len(low) == len(diff) and len(up) == len(diff)
    assert nr == (int(keep_rows.sum()) if keep_rows.sum() > 0 and len(diff) > 0 else 0)
    if nr and len(diff):
        C = (A[keep_rows][:, keep_cols] - B[keep_rows][:, keep_cols])
        for j in range(C.shape[1]):
            v = C[:, j]
            v = v[np.isfinite(v)]
            if v.size == 0:
                assert np.isnan(low[j]) and np.isnan(up[j])
            else:
                assert np.isclose(low[j], np.nanpercentile(v, 2.5)), (trial, j)
                assert np.isclose(up[j], np.nanpercentile(v, 97.5)), (trial, j)
print("all trials passed")
all trials passed

>>> import warnings

def expect_value_error(f, *args):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            f(*args)
        except ValueError:
            return
        raise AssertionError("no ValueError raised")
    # warnings should be empty for error path

    return w

pa = np.array([1.0, np.nan]); pb = np.array([2.0, 3.0])
A = np.ones((5, 2)); B = np.ones((5, 2))

# point not 1-D
try:
    paired_diff(np.ones((2, 1)), pb, A, B); print("FAIL 2D points")
except ValueError: print("ok 2-D points")

# length mismatch
try:
    paired_diff(np.array([1.0, 2.0]), np.array([1.0]), A, B); print("FAIL length")
except ValueError: print("ok length")

# matrices 2-D with m mismatch
try:
    paired_diff(pa, pb, np.ones((5, 3)), np.ones((5, 3))); print("FAIL m")
except ValueError: print("ok m")

# shape mismatch between A and B
try:
    paired_diff(pa, pb, np.ones((5, 2)), np.ones((4, 2))); print("FAIL shape")
except ValueError: print("ok shape")

# matrix 1-D
try:
    paired_diff(pa, pb, np.ones(2), np.ones(2)); print("FAIL 1-D")
except ValueError: print("ok 1-D")

# empty points
low, up, nr = paired_diff(np.array([]), np.array([]), np.empty((0, 0)), np.empty((0, 0)))
print("empty points:", low, up, nr)

# empty rows
low, up, nr = paired_diff(np.array([1.0, 2.0]), np.array([1.0, 2.0]), np.empty((0, 2)), np.empty((0, 2)))
print("empty rows:", low, up, nr)

# no rows kept
A2 = np.full((4, 2), np.nan); B2 = np.ones((4, 2))
low, up, nr = paired_diff(np.array([1.0, 2.0]), np.array([1.0, 2.0]), A2, B2)
print("no rows kept:", low, up, nr)

# all points NaN
low, up, nr = paired_diff(np.array([np.nan, np.nan]), np.array([1.0, 2.0]), np.ones((4, 2)), np.ones((4, 2)))
print("all cols NaN:", low, up, nr)

# all-NaN column within kept rows
A3 = np.ones((6, 2)); B3 = np.ones((6, 2)); A3[:, 0] = np.nan  # column 0 all-NaN in A
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    low, up, nr = paired_diff(np.array([1.0, 1.5]), np.array([1.0, 1.5]), A3, B3)
print("col all NaN:", low, up, nr, "warnings:", len(w))
ok 2-D points
ok length
ok m
ok shape
ok 1-D
empty points: [] [] 0
empty rows: [nan nan] [nan nan] 0
no rows kept: [nan nan] [nan nan] 0
all cols NaN: [] [] 0
col all NaN: [nan  0.] [nan  0.] 6 warnings: 0

```
<!-- answer -->
import numpy as np


def paired_diff(point_a, point_b, A, B):
    """
    Paired bootstrap column-difference percentiles.

    Returns (lower, upper, n_kept_rows): the type-7 2.5% and 97.5%
    percentiles (NaN tolerated within a column) of A - B down each column
    over kept rows/columns, plus the number of kept rows. Kept columns are
    those where both point values are finite; diff = point_a - point_b there.
    Kept rows are those with >=1 finite value in A and >=1 finite value in B.
    If no column or row survives, returns 0 kept rows and NaN bounds of the
    length of diff. Inputs are left untouched.

    Complexity is O(nb * m) time and O(nb * m) temporary memory; no sorting of
    the full array is performed beyond the per-column sort. All percentile
    computations are done explicitly so all-NaN columns produce NaN without
    warnings.
    """
    pa = np.asarray(point_a, dtype=float)
    pb = np.asarray(point_b, dtype=float)
    A = np.asarray(A, dtype=float)
    B = np.asarray(B, dtype=float)

    if pa.ndim != 1 or pb.ndim != 1:
        raise ValueError("point vectors must be 1-D")
    if pa.shape[0] != pb.shape[0]:
        raise ValueError("point vectors must have equal length")
    m = pa.shape[0]
    if A.ndim != 2 or B.ndim != 2:
        raise ValueError("matrices must be 2-D")
    if A.shape != B.shape:
        raise ValueError("matrices must have identical shape")
    if A.shape[1] != m:
        raise ValueError("matrices must have m columns")

    keep_cols = np.isfinite(pa) & np.isfinite(pb)
    diff = pa[keep_cols] - pb[keep_cols]

    keep_rows = np.isfinite(A).any(axis=1) & np.isfinite(B).any(axis=1)
    n_rows = int(keep_rows.sum())

    nd = diff.shape[0]
    lower = np.full(nd, np.nan)
    upper = np.full(nd, np.nan)

    if n_rows == 0 or nd == 0:
        return lower, upper, 0

    A_k = A[keep_rows][:, keep_cols]
    B_k = B[keep_rows][:, keep_cols]
    C = A_k - B_k

    for j in range(nd):
        v = C[:, j]
        v = v[np.isfinite(v)]
        n = v.size
        if n == 0:
            continue
        v = np.sort(v)
        for p, out in ((0.025, lower), (0.975, upper)):
            h = (n - 1) * p
            i = int(np.floor(h))
            f = h - i
            hi = i + 1 if i < n - 1 else n - 1
            out[j] = v[i] * (1.0 - f) + v[hi] * f

    return lower, upper, n_rows
