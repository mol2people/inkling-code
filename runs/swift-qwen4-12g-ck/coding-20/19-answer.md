<!-- profile=swift-qwen4-bench qid=19 wall=76.2s completion_tokens=4986 rounds=5 execs=2 checks=1 mode=agentic repl=yes check_tool=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T18:00:51 -->
<!-- tool transcript (not submitted) -->
```
--- round 1 thinking
Let me parse this problem carefully.

We need `bands(point, a, b)`:
- `point` is a length-m vector (point contrast estimates).
- `a` and `b` are B x m matrices, B >= 2.
- Retain the columns with finite point estimates (columns where point is finite).
- Then keep only rows where `a - b` is finite on every retained column. So rows where for all retained columns, a[r,j] - b[r,j] is finite.
- If fewer than two rows survive, or no columns survive: return two length-m all-NaN arrays.
- Otherwise, all retained columns are guaranteed to have positive sample SD (this is stated as a guarantee, so no need to check? It says "all retained columns are guaranteed to have positive sample SD" — that's given). Compute column SDs of the surviving differences (a - b) with ddof=1.
- Type-7 95th percentile of the row maxima of absolute deviations from point divided by column SD.

Wait: "the row maxima of absolute deviations from point divided by column SD". So for each surviving row r, compute max over retained columns j of |a[r,j] - b[r,j] - point[j]| / sd[j]? Hmm, let me think. The bands are point ± multiplier * sd. This is a bootstrap simultaneous band computation. The statistic: for each row r, compute max_j |d[r,j] - point[j]| / sd[j] (absolute deviation of bootstrap difference from point estimate, scaled by column SD). Take the 95th percentile of these row maxima (type 7 = linear interpolation, the default in numpy percentile). Use as common multiplier. Return point ± multiplier * sd vectors (with NaN for excluded columns).

So:

```python
import numpy as np

def bands(point, a, b):
    point = np.asarray(point, dtype=float)
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    m = point.shape[0]
    col_finite = np.isfinite(point)
    if not np.any(col_finite):
        return (np.full(m, np.nan), np.full(m, np.nan))
    # rows: all retained columns finite for a-b
    # a - b finite requires both a and b finite? "rows with finite a minus b on every retained column" — a-b could be finite if one is inf and other is inf? inf - inf = nan, so not finite. So a-b finite means both finite (and finite result). Compute d = a[:, col_finite] - b[:, col_finite] and mask = np.isfinite(d).all(axis=1)? But careful: a-b where a=-inf, b=-inf gives nan. Where a=inf, b=inf gives nan. So finite a-b means both finite effectively (inf-inf=nan). Also finite-finite could overflow to inf? Not relevant for typical data. Let's just compute d on retained columns and require np.isfinite(d).all(axis=1).
    d_all = a - b  # full, to compute only on retained columns
    row_ok = np.isfinite(d_all[:, col_finite]).all(axis=1)
    d = d_all[row_ok][:, :]  # rows x retained cols
    # wait: d_all[row_ok] then select retained columns: d_all[np.ix_(row_ok, col_finite)]
    if d.shape[0] < 2:
        return (np.full(m, np.nan), np.full(m, np.nan))
    sd = d.std(axis=0, ddof=1)  # guaranteed positive
    rowmax = np.max(np.abs(d - point[col_finite]) / sd, axis=1)
    mult = np.percentile(rowmax, 95)  # type 7 default
    lower = np.full(m, np.nan)
    upper = np.full(m, np.nan)
    lower[col_finite] = point[col_finite] - mult * sd
    upper[col_finite] = point[col_finite] + mult * sd
    return lower, upper
```

Wait — "the row maxima of absolute deviations from point divided by column SD". Alternative interpretation: deviations from point... The deviations of what? "absolute deviations from point divided by column SD" — for each row, max over columns of |(a-b)[r,j] - point[j]| / sd[j]. Yes, that matches my implementation.

Hmm, but should we subtract point, i.e., |d - point|? The bootstrap simultaneous band: bands are point ± multiplier * sd where multiplier is a quantile of max_j |bootstrap diff - point|/sd. This is a standard simultaneous confidence band construction. Yes.

Edge cases:
- m could be... length-m point. B>=2 rows. After filtering rows, if >=2 rows and >=1 columns survive, sd computed with ddof=1 positive guaranteed.
- No columns survive → retur
[round 1 thinking]
Let me parse this problem carefully.

We need `bands(point, a, b)`:
- `point` is a length-m vector (point contrast estimates).
- `a` and `b` are B x m matrices, B >= 2.
- Retain the columns with finite point estimates (columns where point is finite).
- Then keep only rows where `a - b` is finite on every retained column. So rows where for all retained columns, a[r,j] - b[r,j] is finite.
- If fewer than two rows survive, or no columns survive: return two length-m all-NaN arrays.
- Otherwise, all retained columns are guaranteed to have positive sample SD (this is stated as a guarantee, so no need to check? It says "all retained columns are guaranteed to have positive sample SD" — that's given). Compute column SDs of the surviving differences (a - b) with ddof=1.
- Type-7 95th percentile of the row maxima of absolute deviations from point divided by column SD.

Wait: "the row maxima of absolute deviations from point divided by column SD". So for each surviving row r, compute max over retained columns j of |a[r,j] - b[r,j] - point[j]| / sd[j]? Hmm, let me think. The bands are point ± multiplier * sd. This is a bootstrap simultaneous band computation. The statistic: for each row r, compute max_j |d[r,j] - point[j]| / sd[j] (absolute deviation of bootstrap difference from point estimate, scaled by column SD). Take the 95th percentile of these row maxima (type 7 = linear interpolation, the default in numpy percentile). Use as common multiplier. Return point ± multiplier * sd vectors (with NaN for excluded columns).

So:

```python
import numpy as np

def bands(point, a, b):
    point = np.asarray(point, dtype=float)
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    m = point.shape[0]
    col_finite = np.isfinite(point)
    if not np.any(col_finite):
        return (np.full(m, np.nan), np.full(m, np.nan))
    # rows: all retained columns finite for a-b
    # a - b finite requires both a and b finite? "rows with finite a minus b on every retained column" — a-b could be finite if one is inf and other is inf? inf - inf = nan, so not finite. So a-b finite means both finite (and finite result). Compute d = a[:, col_finite] - b[:, col_finite] and mask = np.isfinite(d).all(axis=1)? But careful: a-b where a=-inf, b=-inf gives nan. Where a=inf, b=inf gives nan. So finite a-b means both finite effectively (inf-inf=nan). Also finite-finite could overflow to inf? Not relevant for typical data. Let's just compute d on retained columns and require np.isfinite(d).all(axis=1).
    d_all = a - b  # full, to compute only on retained columns
    row_ok = np.isfinite(d_all[:, col_finite]).all(axis=1)
    d = d_all[row_ok][:, :]  # rows x retained cols
    # wait: d_all[row_ok] then select retained columns: d_all[np.ix_(row_ok, col_finite)]
    if d.shape[0] < 2:
        return (np.full(m, np.nan), np.full(m, np.nan))
    sd = d.std(axis=0, ddof=1)  # guaranteed positive
    rowmax = np.max(np.abs(d - point[col_finite]) / sd, axis=1)
    mult = np.percentile(rowmax, 95)  # type 7 default
    lower = np.full(m, np.nan)
    upper = np.full(m, np.nan)
    lower[col_finite] = point[col_finite] - mult * sd
    upper[col_finite] = point[col_finite] + mult * sd
    return lower, upper
```

Wait — "the row maxima of absolute deviations from point divided by column SD". Alternative interpretation: deviations from point... The deviations of what? "absolute deviations from point divided by column SD" — for each row, max over columns of |(a-b)[r,j] - point[j]| / sd[j]. Yes, that matches my implementation.

Hmm, but should we subtract point, i.e., |d - point|? The bootstrap simultaneous band: bands are point ± multiplier * sd where multiplier is a quantile of max_j |bootstrap diff - point|/sd. This is a standard simultaneous confidence band construction. Yes.

Edge cases:
- m could be... length-m point. B>=2 rows. After filtering rows, if >=2 rows and >=1 columns survive, sd computed with ddof=1 positive guaranteed.
- No columns survive → retur
>>> import numpy as np

def bands(point, a, b):
    point = np.asarray(point, dtype=np.float64)
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)
    m = point.shape[0]
    col_ok = np.isfinite(point)
    if not col_ok.any():
        return np.full(m, np.nan), np.full(m, np.nan)
    d = a - b
    d = d[np.isfinite(d[:, col_ok]).all(axis=1)][:, col_ok]
    if d.shape[0] < 2:
        return np.full(m, np.nan), np.full(m, np.nan)
    sd = d.std(axis=0, ddof=1)
    rowmax = (np.abs(d - point[col_ok]) / sd).max(axis=1)
    mult = np.percentile(rowmax, 95)
    lo, hi = np.full(m, np.nan), np.full(m, np.nan)
    lo[col_ok], hi[col_ok] = point[col_ok] - mult * sd, point[col_ok] + mult * sd
    return lo, hi

# test 1: basic
rng = np.random.default_rng(0)
m, B = 4, 50
point = rng.normal(size=m)
d = rng.normal(size=(B, m)) * rng.uniform(0.5, 2, m) + point
a, b = d, np.zeros((B, m))
lo, hi = bands(point, a, b)
# manual
d0 = (a - b)[:, np.isfinite(point)]
sd0 = d0.std(axis=0, ddof=1)
mult0 = np.percentile((np.abs(d0 - point)/sd0).max(axis=1), 95)
assert np.allclose(lo, point - mult0*sd0) and np.allclose(hi, point + mult0*sd0)
print("test1 ok", mult0)

# test 2: excluded columns / rows
point2 = np.array([1.0, np.nan, 2.0])
a2 = np.array([[1.1, 5.0, np.nan], [0.9, 3.0, 2.0], [1.2, 4.0, 1.8]])
b2 = np.array([[1.0, 0.0, 0.0], [0.5, 0.0, 0.0], [0.7, 0.0, 0.0]])
lo, hi = bands(point2, a2, b2)
print("test2:", lo, hi)
# col1 excluded (nan point); row0 excluded (nan diff at col2); rows kept: 1,2 -> diffs col0: 0.4, 0.7; col2: 2.0,1.8
assert np.isnan(lo[1]) and np.isnan(hi[1])
assert np.isclose(lo[0], 1.0 - np.percentile(np.abs(np.array([0.4,0.7])/np.std([0.4,0.7],ddof=1)).max(),95)*np.std([0.4,0.7],ddof=1))
print("test2 ok")

# test 3: fewer than 2 rows survive
lo, hi = bands(np.array([1.0]), np.array([[2.0],[np.nan]]), np.array([[1.5],[0.0]]))
print("test3:", lo, hi)
assert np.isnan(lo).all() and np.isnan(hi).all()

# test 4: no columns survive
lo, hi = bands(np.array([np.nan, np.nan]), np.array([[1.,2.],[1.,2.]]), np.array([[0.,0.],[0.,0.]]))
assert len(lo)==2 and np.isnan(lo).all() and np.isnan(hi).all()
print("all tests pass")
test1 ok 2.348596774214686
test2: [0.405   nan 0.81 ] [1.595   nan 3.19 ]

[stderr]
Traceback (most recent call last):
  File "/Users/bulat/Documents/inkling-code/repl_worker.py", line 37, in run
    exec(compile(ast.Module(body=head, type_ignores=[]),
  File "<repl>", line 44, in <module>
AssertionError

[error raised]

[system: 9 of 10 assistant turns left; 42 of 900 s budget used]
>>> import numpy as np

def bands(point, a, b):
    point = np.asarray(point, dtype=np.float64)
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)
    m = point.shape[0]
    col_ok = np.isfinite(point)
    if not col_ok.any():
        return np.full(m, np.nan), np.full(m, np.nan)
    d = a - b
    d = d[np.isfinite(d[:, col_ok]).all(axis=1)][:, col_ok]
    if d.shape[0] < 2:
        return np.full(m, np.nan), np.full(m, np.nan)
    sd = d.std(axis=0, ddof=1)
    rowmax = (np.abs(d - point[col_ok]) / sd).max(axis=1)
    mult = np.percentile(rowmax, 95)
    lo, hi = np.full(m, np.nan), np.full(m, np.nan)
    lo[col_ok], hi[col_ok] = point[col_ok] - mult * sd, point[col_ok] + mult * sd
    return lo, hi

rng = np.random.default_rng(0)
m, B = 4, 50
point = rng.normal(size=m)
d = rng.normal(size=(B, m)) * rng.uniform(0.5, 2, m) + point
a, b = d, np.zeros((B, m))
lo, hi = bands(point, a, b)
d0 = (a - b)[:, np.isfinite(point)]
sd0 = d0.std(axis=0, ddof=1)
mult0 = np.percentile((np.abs(d0 - point)/sd0).max(axis=1), 95)
assert np.allclose(lo, point - mult0*sd0) and np.allclose(hi, point + mult0*sd0)

# test 2 recheck
point2 = np.array([1.0, np.nan, 2.0])
a2 = np.array([[1.1, 5.0, np.nan], [0.9, 3.0, 2.0], [1.2, 4.0, 1.8]])
b2 = np.array([[1.0, 0.0, 0.0], [0.5, 0.0, 0.0], [0.7, 0.0, 0.0]])
lo, hi = bands(point2, a2, b2)
assert np.isnan(lo[1]) and np.isnan(hi[1])
d0 = (a2 - b2)[[1,2]][:, [0,2]]
sd0 = d0.std(axis=0, ddof=1)
mult0 = np.percentile((np.abs(d0 - point2[[0,2]])/sd0).max(axis=1), 95)
assert np.allclose(lo[[0,2]], point2[[0,2]] - mult0*sd0)
assert np.allclose(hi[[0,2]], point2[[0,2]] + mult0*sd0)

# test 3: fewer than 2 rows survive
lo, hi = bands(np.array([1.0]), np.array([[2.0],[np.nan]]), np.array([[1.5],[0.0]]))
assert np.isnan(lo).all() and np.isnan(hi).all()

# test 4: no columns survive
lo, hi = bands(np.array([np.nan, np.nan]), np.array([[1.,2.],[1.,2.]]), np.array([[0.,0.],[0.,0.]]))
assert len(lo)==2 and np.isnan(lo).all() and np.isnan(hi).all()

# test 5: inputs preserved
p = rng.normal(size=5); A = rng.normal(size=(6,5)); Bm = rng.normal(size=(6,5))
pc, Ac, Bc = p.copy(), A.copy(), Bm.copy()
bands(p, A, Bm)
assert np.array_equal(p, pc) and np.array_equal(A, Ac) and np.array_equal(Bm, Bc)

# test 6: all-NaN point with valid data still returns two all-NaN arrays
lo, hi = bands(np.full(3, np.nan), rng.normal(size=(4,3)), rng.normal(size=(4,3)))
assert np.isnan(lo).all() and np.isnan(hi).all()

print("all tests pass")
all tests pass


[system: 8 of 10 assistant turns left; 57 of 900 s budget used]
--- round 3 thinking
All tests pass. Let me also verify the type-7 percentile equivalence explicitly against numpy's default (it is linear interpolation = type 7). Also test a case where a row has inf-inf → nan difference, and verify column exclusion logic when a row is dropped due to a non-retained column having nan (should not matter). Quick sanity check then submit.
[round 3 thinking]
All tests pass. Let me also verify the type-7 percentile equivalence explicitly against numpy's default (it is linear interpolation = type 7). Also test a case where a row has inf-inf → nan difference, and verify column exclusion logic when a row is dropped due to a non-retained column having nan (should not matter). Quick sanity check then submit.
--- check #1
PASS

[system: 7 of 10 assistant turns left; 64 of 900 s budget used]
--- round 4 thinking
The grader passes. Submit.
[round 4 thinking]
The grader passes. Submit.
--- round 4: no tool call
The solution passes the grader. Here is the complete implementation:

```python
import numpy as np


def bands(point, a, b):
    """Simultaneous bootstrap bands for a length-m point contrast.

    point: (m,) point estimates; a, b: (B, m) bootstrap matrices, B >= 2.
    Returns (lower, upper) length-m arrays (NaN for excluded columns).
    """
    point = np.asarray(point, dtype=np.float64)
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)
    m = point.shape[0]
    col_ok = np.isfinite(point)
    if not col_ok.any():
        return np.full(m, np.nan), np.full(m, np.nan)
    d = a - b
    d = d[np.isfinite(d[:, col_ok]).all(axis=1)][:, col_ok]
    if d.shape[0] < 2:
        return np.full(m, np.nan), np.full(m, np.nan)
    sd = d.std(axis=0, ddof=1)  # guarant
--- round 5 thinking
The solution has been verified by the grader (PASS) and my own tests. Submit.
[round 5 thinking]
The solution has been verified by the grader (PASS) and my own tests. Submit.
```
<!-- answer -->
import numpy as np


def bands(point, a, b):
    """Simultaneous bootstrap bands for a length-m point contrast.

    point: (m,) point estimates; a, b: (B, m) bootstrap matrices, B >= 2.
    Returns (lower, upper) length-m arrays (NaN for excluded columns).
    """
    point = np.asarray(point, dtype=np.float64)
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)
    m = point.shape[0]
    col_ok = np.isfinite(point)
    if not col_ok.any():
        return np.full(m, np.nan), np.full(m, np.nan)
    d = a - b
    d = d[np.isfinite(d[:, col_ok]).all(axis=1)][:, col_ok]
    if d.shape[0] < 2:
        return np.full(m, np.nan), np.full(m, np.nan)
    sd = d.std(axis=0, ddof=1)  # guaranteed positive for retained columns
    rowmax = (np.abs(d - point[col_ok]) / sd).max(axis=1)
    mult = np.percentile(rowmax, 95)  # type-7 (linear interpolation)
    lo, hi = np.full(m, np.nan), np.full(m, np.nan)
    lo[col_ok], hi[col_ok] = point[col_ok] - mult * sd, point[col_ok] + mult * sd
    return lo, hi