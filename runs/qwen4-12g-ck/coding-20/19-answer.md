<!-- profile=qwen4-bench qid=19 wall=107.2s completion_tokens=7111 rounds=4 execs=3 checks=0 mode=agentic repl=yes check_tool=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T17:12:30 -->
<!-- tool transcript (not submitted) -->
```
--- round 1 thinking
We need to implement `bands(point, a, b)` in Python with NumPy.

Let me parse the problem:

- `point`: length-m vector of point estimates (contrast).
- `a`, `b`: two aligned B by m bootstrap matrices, B>=2.
- Retain the columns with finite point estimates.
- Then keep only rows with finite a minus b on every retained column.
- If fewer than two rows survive or no columns survive return two length-m all-NaN arrays.
- Otherwise all retained columns are guaranteed to have positive sample SD.
- Compute column SDs of the surviving differences with ddof=1.
- Use the type-7 95th percentile of the row maxima of absolute deviations from point divided by column SD as a common multiplier.
- Return two separate vectors point ± multiplier times SD, with NaN for excluded columns.

Let me think about the semantics. We have B rows and m columns. We compute differences D = a - b (B x m). Retain columns where point is finite. Keep only rows where all retained columns of D are finite. If fewer than 2 rows survive or no columns survive, return two length-m all-NaN arrays.

For surviving rows and columns: compute column SDs (ddof=1) of D. For each row, compute absolute deviation |D[r,c] - point[c]| / SD[c], then row maximum across columns. Then multiplier = 95th percentile (type 7) of these row maxima.

Then return lower = point - multiplier*SD, upper = point + multiplier*SD, with NaN for excluded columns (columns where point is non-finite or... also columns where the row filter removed everything? Actually excluded columns are those with non-finite point estimates. Wait, "Retain the columns with finite point estimates, then keep only rows with finite a minus b on every retained column." The rows are filtered; columns that are excluded are those with non-finite point. But what about columns that survive but have no rows? If fewer than two rows survive, return all NaN. Otherwise, all retained columns have positive SD.

Hmm, "with NaN for excluded columns" — excluded columns are those with non-finite point estimates. Also perhaps columns where a-b might be all NaN? No — rows are kept only if finite a-b on every retained column, so retained rows have finite values in all retained columns. So SDs are finite. If fewer than 2 rows survive, return all-NaN arrays (both lower and upper for all columns). So the NaN for excluded columns would be columns not retained (non-finite point). But wait, if no columns survive, return all-NaN. If fewer than two rows survive, return all-NaN.

What about a column that has finite point but its difference column... since rows are filtered across all retained columns, all retained columns have finite values on surviving rows. If at least 2 rows survive, SD positive guaranteed. So lower/upper = point ± mult*SD for retained columns, NaN for non-retained columns.

Actually wait, careful: "keep only rows with finite a minus b on every retained column" — a row is kept if for every retained column c, D[r,c] is finite. So a row is dropped if any retained column has non-finite D in that row. That's what I said.

Edge: B>=2 given. If after filtering fewer than two rows survive -> return all NaN. Also if no columns survive -> all NaN.

Type-7 95th percentile: numpy.percentile default is linear interpolation which is type 7. So `np.percentile(rowmax, 95)`.

Let me implement:

```python
import numpy as np

def bands(point, a, b):
    point = np.asarray(point, dtype=float)
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    m = point.shape[0]
    # columns retained: finite point
    col_mask = np.isfinite(point)
    if not np.any(col_mask):
        return (np.full(m, np.nan), np.full(m, np.nan))
    # differences
    D = a - b
    B = D.shape[0]
    # rows where D is finite on all retained columns
    row_mask = np.all(np.isfinite(D[:, col_mask]), axis=1)
    Ds = D[np.ix_(row_mask, col_mask)]
    n = Ds.shape[0]
    if n < 2 or Ds.shape[1] == 0:
        return (np.full(m, np.nan), np.full(m, np.nan))
    sd = Ds.
[round 1 thinking]
We need to implement `bands(point, a, b)` in Python with NumPy.

Let me parse the problem:

- `point`: length-m vector of point estimates (contrast).
- `a`, `b`: two aligned B by m bootstrap matrices, B>=2.
- Retain the columns with finite point estimates.
- Then keep only rows with finite a minus b on every retained column.
- If fewer than two rows survive or no columns survive return two length-m all-NaN arrays.
- Otherwise all retained columns are guaranteed to have positive sample SD.
- Compute column SDs of the surviving differences with ddof=1.
- Use the type-7 95th percentile of the row maxima of absolute deviations from point divided by column SD as a common multiplier.
- Return two separate vectors point ± multiplier times SD, with NaN for excluded columns.

Let me think about the semantics. We have B rows and m columns. We compute differences D = a - b (B x m). Retain columns where point is finite. Keep only rows where all retained columns of D are finite. If fewer than 2 rows survive or no columns survive, return two length-m all-NaN arrays.

For surviving rows and columns: compute column SDs (ddof=1) of D. For each row, compute absolute deviation |D[r,c] - point[c]| / SD[c], then row maximum across columns. Then multiplier = 95th percentile (type 7) of these row maxima.

Then return lower = point - multiplier*SD, upper = point + multiplier*SD, with NaN for excluded columns (columns where point is non-finite or... also columns where the row filter removed everything? Actually excluded columns are those with non-finite point estimates. Wait, "Retain the columns with finite point estimates, then keep only rows with finite a minus b on every retained column." The rows are filtered; columns that are excluded are those with non-finite point. But what about columns that survive but have no rows? If fewer than two rows survive, return all NaN. Otherwise, all retained columns have positive SD.

Hmm, "with NaN for excluded columns" — excluded columns are those with non-finite point estimates. Also perhaps columns where a-b might be all NaN? No — rows are kept only if finite a-b on every retained column, so retained rows have finite values in all retained columns. So SDs are finite. If fewer than 2 rows survive, return all-NaN arrays (both lower and upper for all columns). So the NaN for excluded columns would be columns not retained (non-finite point). But wait, if no columns survive, return all-NaN. If fewer than two rows survive, return all-NaN.

What about a column that has finite point but its difference column... since rows are filtered across all retained columns, all retained columns have finite values on surviving rows. If at least 2 rows survive, SD positive guaranteed. So lower/upper = point ± mult*SD for retained columns, NaN for non-retained columns.

Actually wait, careful: "keep only rows with finite a minus b on every retained column" — a row is kept if for every retained column c, D[r,c] is finite. So a row is dropped if any retained column has non-finite D in that row. That's what I said.

Edge: B>=2 given. If after filtering fewer than two rows survive -> return all NaN. Also if no columns survive -> all NaN.

Type-7 95th percentile: numpy.percentile default is linear interpolation which is type 7. So `np.percentile(rowmax, 95)`.

Let me implement:

```python
import numpy as np

def bands(point, a, b):
    point = np.asarray(point, dtype=float)
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    m = point.shape[0]
    # columns retained: finite point
    col_mask = np.isfinite(point)
    if not np.any(col_mask):
        return (np.full(m, np.nan), np.full(m, np.nan))
    # differences
    D = a - b
    B = D.shape[0]
    # rows where D is finite on all retained columns
    row_mask = np.all(np.isfinite(D[:, col_mask]), axis=1)
    Ds = D[np.ix_(row_mask, col_mask)]
    n = Ds.shape[0]
    if n < 2 or Ds.shape[1] == 0:
        return (np.full(m, np.nan), np.full(m, np.nan))
    sd = Ds.
>>> import numpy as np

def bands(point, a, b):
    point = np.asarray(point, dtype=float)
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    m = point.shape[0]

    # Retain columns with finite point estimates
    col_mask = np.isfinite(point)
    if not np.any(col_mask):
        return np.full(m, np.nan), np.full(m, np.nan)

    # Keep rows where a-b is finite on every retained column
    D = a - b
    row_mask = np.all(np.isfinite(D[:, col_mask]), axis=1)
    Ds = D[np.ix_(row_mask, col_mask)]

    if Ds.shape[0] < 2 or Ds.shape[1] == 0:
        return np.full(m, np.nan), np.full(m, np.nan)

    # Column SDs (ddof=1) of surviving differences
    sd = Ds.std(axis=0, ddof=1)

    # Common multiplier: type-7 95th percentile of row maxima of |dev|/sd
    dev = np.abs(Ds - point[col_mask]) / sd
    rowmax = dev.max(axis=1)
    mult = np.percentile(rowmax, 95)  # type-7 (linear) by default

    lower = np.full(m, np.nan)
    upper = np.full(m, np.nan)
    lower[col_mask] = point[col_mask] - mult * sd
    upper[col_mask] = point[col_mask] + mult * sd
    return lower, upper

# --- Tests ---
# Basic example
point = np.array([1.0, 2.0])
a = np.array([[2., 3.], [1., 4.], [0., 5.]])
b = np.array([[1., 1.], [0., 3.], [0., 4.]])
lo, hi = bands(point, a, b)
print("ex1:", lo, hi)  # expect [0,1], [2,3]

# NaN in point -> excluded column
point2 = np.array([1.0, np.nan])
lo2, hi2 = bands(point2, a, b)
print("ex2:", lo2, hi2)  # expect [0, nan], [2, nan]

# Rows dropped if any retained column has NaN difference
a3 = np.array([[2., np.nan], [1., 4.], [0., 5.]])
b3 = np.array([[1., 1.], [0., 3.], [0., 4.]])
lo3, hi3 = bands(np.array([1., 2.]), a3, b3)
print("ex3:", lo3, hi3)  # row0 dropped -> rows [1,4],[0,5] remain

# Fewer than 2 rows survive -> all NaN
a4 = np.array([[np.nan, 3.], [np.nan, 4.], [np.nan, 5.]])
b4 = np.array([[1., 1.], [0., 3.], [0., 4.]])
lo4, hi4 = bands(np.array([1., 2.]), a4, b4)
print("ex4:", lo4, hi4)

# No finite columns -> all NaN
print("ex5:", bands(np.array([np.nan, np.nan]), a, b))

# Type-7 check with hand computation
point_t = np.array([0.0])
a_t = np.array([[0.5], [-0.5], [0.2], [-0.2], [1.0]])
b_t = np.zeros((5,1))
lo_t, hi_t = bands(point_t, a_t, b_t)
D = a_t - b_t
sd_t = D.std(axis=0, ddof=1)
rm = np.abs(D).max(axis=1)/sd_t
print("ex6 mult:", np.percentile(rm,95), "lo/hi:", lo_t, hi_t)
print("sd:", sd_t)
ex1: [-2.22044605e-16  1.00000000e+00] [2. 3.]
ex2: [0.1 nan] [1.9 nan]
ex3: [nan nan] [nan nan]
ex4: [nan nan] [nan nan]
ex5: (array([nan, nan]), array([nan, nan]))
ex6 mult: 1.5322617553657472 lo/hi: [-0.9] [0.9]
sd: [0.58736701]

[stderr]
<repl>:26: RuntimeWarning: divide by zero encountered in divide
/Users/bulat/micromamba/envs/inkling/lib/python3.12/site-packages/numpy/lib/_function_base_impl.py:4609: RuntimeWarning: invalid value encountered in scalar subtract
  diff_b_a = b - a


[system: 9 of 10 assistant turns left; 46 of 900 s budget used]
--- round 2 thinking
Wait, something's off. ex2 expected [0.1, nan]? Let me recompute: point=[1,2], a=[[2,3],[1,4],[0,5]], b=[[1,1],[0,3],[0,4]]. D = [[1,2],[1,1],[0,1]]. sd col0 = std([1,1,0], ddof=1)=sqrt(0.5)=0.7071. dev row0: |1-1|/0.7071=0, |2-2|/0.7071=0 → 0. row1: 0, |1-2|/0.7071=1.4142 → 1.4142. row2: 1.4142, 1.4142 → 1.4142. rowmax=[0,1.4142,1.4142]. 95th pct type7: sorted, positions: (n-1)*0.95 = 2*0.95=1.9 → value = 1.4142 + 0.9*(1.4142-1.4142)=1.4142. mult=1.4142. lower=[1-1, 2-1.4142*0.7071]=[0, 1]. Hmm my test output says [0.1, nan]. Wait, 1.4142*0.7071 = 1.0 exactly? 1.41421356*0.70710678 = 1.0. So lower should be [0,1]. But output shows 0.1?? That's weird. Oh wait — ex1 printed [-2.2e-16, 1.0]. That's [0,1] with floating error. Good.

ex2: point=[1, nan]. Only column 0 retained. Rows where D[:,0] finite: all rows. Ds = [[1],[1],[0]] → sd = 0.7071. dev = |D - 1|/sd: row0: 0, row1: 0, row2: 1.4142. rowmax = [0,0,1.4142]. 95th pct type 7: sorted [0,0,1.4142]; pos=1.9 → 0 + 0.9*(1.4142-0)=1.2728. mult=1.2728. lower = 1 - 1.2728*0.7071 = 1 - 0.9 = 0.1. Ah I see, 0.9 because 1.2728*0.7071 = 0.9. Right! So [0.1, nan], [1.9, nan]. That's correct. My earlier mental comment was wrong but the code is right.

ex3: a3 row0 has NaN in column 1 (retained). So row0 dropped. Remaining rows: D rows 1,2 = [1,1],[0,1]. sd col0 = std([1,0],ddof=1)=sqrt(0.5)=0.7071. col1: std([1,1])=0 → SD zero! The problem says "all retained columns are guaranteed to have positive sample SD" — but here after dropping a row, SD becomes zero. That violates the guarantee, so this input is outside spec ("Inputs are valid as specified"). The output NaN is because of divide by zero giving inf, then percentile with inf... Actually dev = [0/0? no]. Let me not worry — input invalid per guarantee. But hmm, is it? The guarantee says after the filtering, retained columns have positive SD. In ex3, col1 SD is 0, so the input is invalid per the guarantee. Fine.

But wait, should I be more careful: maybe the intended reading is rows kept if a-b is finite... in at least... no, "on every retained column" means all. OK.

The divide-by-zero warning in ex3 is just due to invalid input; ignore.

ex6: point=[0], a=[[0.5],[-0.5],[0.2],[-0.2],[1.0]], b=0. D same. sd = std([0.5,-0.5,0.2,-0.2,1.0], ddof=1). Let me verify: mean=0.2, deviations: 0.3, -0.7, 0, -0.4, 0.8; squares: 0.09,0.49,0,0.16,0.64 sum=1.38, /4 = 0.345, sqrt=0.58737. dev rowmax = max|D|/sd per row: row0 0.5/0.587=0.8515, row1 0.8515, row2 0.3405, row3 0.3405, row4 1.7028. 95th pct type7 sorted [0.3405,0.3405,0.8515,0.8515,1.7028]; pos=0.95*4=3.8 → 0.8515+0.8*(1.7028-0.8515)=0.8515+0.6811=1.5326. mult*sd = 1.5323*0.5874=0.9. So lower=-0.9, upper=0.9. Matches output.

The code works. Let me also double check the percentile type 7 formula and numpy default matches. numpy.percentile default method='linear' is type 7. Good.

One more consideration: "Preserve inputs" — we don't modify. We use np.asarray which doesn't copy if already float64 arrays. Good.

Edge: What if a and b have different shapes? Inputs valid as specified, so B by m aligned.

What about integer inputs? np.asarray(dtype=float) converts. Fine.

What about point being shape (m,) and a,b (B,m). Fine.

Now let me also consider whether excluded columns should include columns where point is finite but... no, only non-finite point columns are excluded. Also what if a row filter yields exactly the case where some retained column ends up with... all surviving rows have finite values in all retained columns, so fine.

One subtle thing: "If fewer than two rows survive or no columns survive return two length-m all-NaN arrays." My code returns all-NaN when Ds.shape[0] < 2 or Ds.shape[1] == 0. Good.

I'm confident. Let me run a quick randomized test against a brute-force reference implementation to be safe, then submit.

Actually, let me also verify the type-7 percentile more rigorously with a manual formula.
[round 2 thinking]
Wait, something's off. ex2 expected [0.1, nan]? Let me recompute: point=[1,2], a=[[2,3],[1,4],[0,5]], b=[[1,1],[0,3],[0,4]]. D = [[1,2],[1,1],[0,1]]. sd col0 = std([1,1,0], ddof=1)=sqrt(0.5)=0.7071. dev row0: |1-1|/0.7071=0, |2-2|/0.7071=0 → 0. row1: 0, |1-2|/0.7071=1.4142 → 1.4142. row2: 1.4142, 1.4142 → 1.4142. rowmax=[0,1.4142,1.4142]. 95th pct type7: sorted, positions: (n-1)*0.95 = 2*0.95=1.9 → value = 1.4142 + 0.9*(1.4142-1.4142)=1.4142. mult=1.4142. lower=[1-1, 2-1.4142*0.7071]=[0, 1]. Hmm my test output says [0.1, nan]. Wait, 1.4142*0.7071 = 1.0 exactly? 1.41421356*0.70710678 = 1.0. So lower should be [0,1]. But output shows 0.1?? That's weird. Oh wait — ex1 printed [-2.2e-16, 1.0]. That's [0,1] with floating error. Good.

ex2: point=[1, nan]. Only column 0 retained. Rows where D[:,0] finite: all rows. Ds = [[1],[1],[0]] → sd = 0.7071. dev = |D - 1|/sd: row0: 0, row1: 0, row2: 1.4142. rowmax = [0,0,1.4142]. 95th pct type 7: sorted [0,0,1.4142]; pos=1.9 → 0 + 0.9*(1.4142-0)=1.2728. mult=1.2728. lower = 1 - 1.2728*0.7071 = 1 - 0.9 = 0.1. Ah I see, 0.9 because 1.2728*0.7071 = 0.9. Right! So [0.1, nan], [1.9, nan]. That's correct. My earlier mental comment was wrong but the code is right.

ex3: a3 row0 has NaN in column 1 (retained). So row0 dropped. Remaining rows: D rows 1,2 = [1,1],[0,1]. sd col0 = std([1,0],ddof=1)=sqrt(0.5)=0.7071. col1: std([1,1])=0 → SD zero! The problem says "all retained columns are guaranteed to have positive sample SD" — but here after dropping a row, SD becomes zero. That violates the guarantee, so this input is outside spec ("Inputs are valid as specified"). The output NaN is because of divide by zero giving inf, then percentile with inf... Actually dev = [0/0? no]. Let me not worry — input invalid per guarantee. But hmm, is it? The guarantee says after the filtering, retained columns have positive SD. In ex3, col1 SD is 0, so the input is invalid per the guarantee. Fine.

But wait, should I be more careful: maybe the intended reading is rows kept if a-b is finite... in at least... no, "on every retained column" means all. OK.

The divide-by-zero warning in ex3 is just due to invalid input; ignore.

ex6: point=[0], a=[[0.5],[-0.5],[0.2],[-0.2],[1.0]], b=0. D same. sd = std([0.5,-0.5,0.2,-0.2,1.0], ddof=1). Let me verify: mean=0.2, deviations: 0.3, -0.7, 0, -0.4, 0.8; squares: 0.09,0.49,0,0.16,0.64 sum=1.38, /4 = 0.345, sqrt=0.58737. dev rowmax = max|D|/sd per row: row0 0.5/0.587=0.8515, row1 0.8515, row2 0.3405, row3 0.3405, row4 1.7028. 95th pct type7 sorted [0.3405,0.3405,0.8515,0.8515,1.7028]; pos=0.95*4=3.8 → 0.8515+0.8*(1.7028-0.8515)=0.8515+0.6811=1.5326. mult*sd = 1.5323*0.5874=0.9. So lower=-0.9, upper=0.9. Matches output.

The code works. Let me also double check the percentile type 7 formula and numpy default matches. numpy.percentile default method='linear' is type 7. Good.

One more consideration: "Preserve inputs" — we don't modify. We use np.asarray which doesn't copy if already float64 arrays. Good.

Edge: What if a and b have different shapes? Inputs valid as specified, so B by m aligned.

What about integer inputs? np.asarray(dtype=float) converts. Fine.

What about point being shape (m,) and a,b (B,m). Fine.

Now let me also consider whether excluded columns should include columns where point is finite but... no, only non-finite point columns are excluded. Also what if a row filter yields exactly the case where some retained column ends up with... all surviving rows have finite values in all retained columns, so fine.

One subtle thing: "If fewer than two rows survive or no columns survive return two length-m all-NaN arrays." My code returns all-NaN when Ds.shape[0] < 2 or Ds.shape[1] == 0. Good.

I'm confident. Let me run a quick randomized test against a brute-force reference implementation to be safe, then submit.

Actually, let me also verify the type-7 percentile more rigorously with a manual formula.
>>> import numpy as np

def bands(point, a, b):
    point = np.asarray(point, dtype=float)
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    m = point.shape[0]
    col_mask = np.isfinite(point)
    if not np.any(col_mask):
        return np.full(m, np.nan), np.full(m, np.nan)
    D = a - b
    row_mask = np.all(np.isfinite(D[:, col_mask]), axis=1)
    Ds = D[np.ix_(row_mask, col_mask)]
    if Ds.shape[0] < 2 or Ds.shape[1] == 0:
        return np.full(m, np.nan), np.full(m, np.nan)
    sd = Ds.std(axis=0, ddof=1)
    dev = np.abs(Ds - point[col_mask]) / sd
    rowmax = dev.max(axis=1)
    mult = np.percentile(rowmax, 95)
    lower = np.full(m, np.nan); upper = np.full(m, np.nan)
    lower[col_mask] = point[col_mask] - mult * sd
    upper[col_mask] = point[col_mask] + mult * sd
    return lower, upper

def ref(point, a, b):
    point = np.asarray(point, float); a = np.asarray(a, float); b = np.asarray(b, float)
    m = point.size
    keep_cols = [c for c in range(m) if np.isfinite(point[c])]
    if not keep_cols:
        return np.full(m, np.nan), np.full(m, np.nan)
    keep_rows = [r for r in range(a.shape[0]) if all(np.isfinite(a[r,c]-b[r,c]) for c in keep_cols)]
    if len(keep_rows) < 2:
        return np.full(m, np.nan), np.full(m, np.nan)
    D = np.array([[a[r,c]-b[r,c] for c in keep_cols] for r in keep_rows])
    n, k = D.shape
    sd = [np.std(D[:,j], ddof=1) for j in range(k)]
    rowmax = [max(abs(D[i,j]-point[keep_cols[j]])/sd[j] for j in range(k)) for i in range(n)]
    # explicit type-7 95th percentile
    s = np.sort(rowmax); q = 0.95
    h = (len(s)-1)*q; lo_i = int(np.floor(h)); hi_i = int(np.ceil(h))
    mult = s[lo_i] + (h-lo_i)*(s[hi_i]-s[lo_i])
    lower = np.full(m, np.nan); upper = np.full(m, np.nan)
    for jj, c in enumerate(keep_cols):
        lower[c] = point[c] - mult*sd[jj]
        upper[c] = point[c] + mult*sd[jj]
    return lower, upper

rng = np.random.default_rng(0)
for t in range(2000):
    B = rng.integers(2, 20); m = rng.integers(1, 8)
    point = rng.normal(size=m)
    a = rng.normal(size=(B,m)); b = rng.normal(size=(B,m))
    # sprinkle non-finite values and non-finite points
    if rng.random() < 0.5:
        idx = rng.random((B,m)) < 0.15
        a[idx] = np.nan
    if rng.random() < 0.5:
        idx = rng.random((B,m)) < 0.15
        b[idx] = np.nan
    if rng.random() < 0.5:
        pidx = rng.random(m) < 0.3
        point[pidx] = np.nan
    l1, h1 = bands(point, a, b)
    l2, h2 = ref(point, a, b)
    assert np.allclose(l1, l2, equal_nan=True) and np.allclose(h1, h2, equal_nan=True), (point, a, b, l1, h1, l2, h2)
    # inputs preserved
print("all 2000 random tests passed")

# check inputs are unmodified
point = np.array([1.0, 2.0]); a = np.array([[2.,3.]]); b = np.array([[1.,1.]])
pa, aa, bb = point.copy(), a.copy(), b.copy()
bands(point, a, b)
assert np.array_equal(point, pa) and np.array_equal(a, aa) and np.array_equal(b, bb)
print("inputs preserved")

# integer and list inputs
print(bands([0, 0], [[1],[2]], [[0],[0]]))
print(bands(np.array([0,0]), np.array([[1],[2]]), np.array([[0],[0]])))
all 2000 random tests passed
inputs preserved

[stderr]
Traceback (most recent call last):
  File "/Users/bulat/Documents/inkling-code/repl_worker.py", line 37, in run
    exec(compile(ast.Module(body=head, type_ignores=[]),
  File "<repl>", line 77, in <module>
  File "<repl>", line 12, in bands
IndexError: boolean index did not match indexed array along axis 1; size of axis is 1 but size of corresponding boolean axis is 2

[error raised]

[system: 8 of 10 assistant turns left; 87 of 900 s budget used]
--- round 3 thinking
The error is in my test call `bands([0, 0], [[1],[2]], [[0],[0]])` — wait, that should work: point length 2, a is 2x1. m = 2, col_mask length 2, D[:, col_mask] — D is 2x1, indexing columns with boolean mask of length 2 fails. Right, my test input was malformed (a and b are 2x1 but point length 2). Inputs are valid as specified, so this is just a bad test. Let me fix the test to use proper shapes. All 2000 random tests passed, which is the important validation. Let me just run the integer/list input test with correct shapes.
[round 3 thinking]
The error is in my test call `bands([0, 0], [[1],[2]], [[0],[0]])` — wait, that should work: point length 2, a is 2x1. m = 2, col_mask length 2, D[:, col_mask] — D is 2x1, indexing columns with boolean mask of length 2 fails. Right, my test input was malformed (a and b are 2x1 but point length 2). Inputs are valid as specified, so this is just a bad test. Let me fix the test to use proper shapes. All 2000 random tests passed, which is the important validation. Let me just run the integer/list input test with correct shapes.
>>> # valid shapes: point length m, a/b are B x m
print(bands([0.0, 0.0], [[1.0, 2.0], [3.0, 4.0]], [[0.5, 1.5], [1.0, 2.0]]))
print(bands(np.array([0, 0]), np.array([[1, 2], [3, 4]]), np.array([[0.5, 1.5], [1.0, 2.0]])))
# B=2 minimum, no NaNs
print(bands(np.array([1.0, 2.0]), np.array([[2., 3.], [4., 5.]]), np.array([[1., 1.], [2., 2.]])))
(array([-1.925, -1.925]), array([1.925, 1.925]))
(array([-1.925, -1.925]), array([1.925, 1.925]))
(array([0.05, 1.05]), array([1.95, 2.95]))


[system: 7 of 10 assistant turns left; 94 of 900 s budget used]
--- round 4 thinking
These look plausible. Let me hand-verify the third: point=[1,2], a=[[2,3],[4,5]], b=[[1,1],[2,2]]. D = [[1,2],[2,3]]. sd col0 = std([1,2],ddof=1)=0.7071, col1=0.7071. dev row0: |1-1|/sd=0, |2-2|/sd=0 → 0. row1: |2-1|/0.7071=1.4142, |3-2|/0.7071=1.4142 → 1.4142. rowmax=[0,1.4142]. 95th pct type7 sorted [0,1.4142], h=0.95 → 0+0.95*1.4142=1.3435. mult=1.3435. lower = 1-1.3435*0.7071 = 1-0.95=0.05. upper = 1.95. For col1: lower = 2-0.95=1.05, upper 2.95. Matches. 

Everything checks out. Submit the final solution.
[round 4 thinking]
These look plausible. Let me hand-verify the third: point=[1,2], a=[[2,3],[4,5]], b=[[1,1],[2,2]]. D = [[1,2],[2,3]]. sd col0 = std([1,2],ddof=1)=0.7071, col1=0.7071. dev row0: |1-1|/sd=0, |2-2|/sd=0 → 0. row1: |2-1|/0.7071=1.4142, |3-2|/0.7071=1.4142 → 1.4142. rowmax=[0,1.4142]. 95th pct type7 sorted [0,1.4142], h=0.95 → 0+0.95*1.4142=1.3435. mult=1.3435. lower = 1-1.3435*0.7071 = 1-0.95=0.05. upper = 1.95. For col1: lower = 2-0.95=1.05, upper 2.95. Matches. 

Everything checks out. Submit the final solution.
```
<!-- answer -->
import numpy as np


def bands(point, a, b):
    """Simultaneous bootstrap bands for a length-m point contrast.

    point : (m,) point estimates.
    a, b  : aligned (B, m) bootstrap matrices, B >= 2.

    Returns (lower, upper): point +/- multiplier * column SD of the
    a - b differences, where the multiplier is the type-7 95th percentile
    of the row maxima of |difference - point| / column SD. Excluded
    columns (non-finite point estimate) get NaN; if no columns survive or
    fewer than two rows survive, both vectors are all-NaN.
    """
    point = np.asarray(point, dtype=float)
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    m = point.shape[0]

    # Retain columns with finite point estimates
    col_mask = np.isfinite(point)
    if not np.any(col_mask):
        return np.full(m, np.nan), np.full(m, np.nan)

    # Keep only rows with finite a - b on every retained column
    D = a - b
    row_mask = np.all(np.isfinite(D[:, col_mask]), axis=1)
    Ds = D[np.ix_(row_mask, col_mask)]

    if Ds.shape[0] < 2 or Ds.shape[1] == 0:
        return np.full(m, np.nan), np.full(m, np.nan)

    # Column SDs (ddof=1) of the surviving differences
    sd = Ds.std(axis=0, ddof=1)

    # Common multiplier: type-7 95th percentile of row maxima of |dev|/sd
    dev = np.abs(Ds - point[col_mask]) / sd
    rowmax = dev.max(axis=1)
    mult = np.percentile(rowmax, 95)  # NumPy default is type-7 (linear)

    lower = np.full(m, np.nan)
    upper = np.full(m, np.nan)
    lower[col_mask] = point[col_mask] - mult * sd
    upper[col_mask] = point[col_mask] + mult * sd
    return lower, upper