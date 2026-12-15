<!-- profile=qwen4-bench qid=8 wall=155.0s completion_tokens=10279 rounds=5 execs=4 checks=0 mode=agentic repl=yes check_tool=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T17:32:00 -->
<!-- tool transcript (not submitted) -->
```
--- round 1 thinking
We need implement adjust_pvalues(p) returning tuple of two float64 arrays BH and Holm, same shape. Need handle NaN/inf: ignore non-finite entries, leave NaN in outputs at same positions; clip finite p to [0,1]; m number finite entries. Sorted finite values ascending. BH formula: for sorted ascending p_(1..m), BH adjusted: min over r'>=r of m*p_(r')/r'. Equivalently cumulative minimum from largest rank backwards. Holm: max over r'<=r of (m-r'+1)*p_(r'), cumulative max from smallest rank forward. Both capped at 1, ties equal. Return arrays same shape. Empty and all-NaN return arrays NaNs. Support non-contiguous input (i.e., arrays may be non-contiguous views; operations should work). Preserve inputs (no modification). Double precision.

Potential pitfalls: NaN comparisons; finite includes -inf? Non-finite: inf and nan. Clip finite p to [0,1]: so negative finite -> 0, >1 ->1.

Need sorted order with ties: sorting stable? Ties must receive equal adjusted values. BH cumulative min ensures ties equal? If sorted values tie at adjacent positions, cumulative min from right: for BH at rank r with p equal to next... Actually ties receive equal adjusted values guaranteed by cumulative computations? Let's verify: BH values are computed from sorted list with ties in arbitrary order among equal values; cumulative min ensures monotonic nondecreasing BH. For equal p at ranks r and r+1, BH(r) = min_{r'>=r} m p_r'/r', BH(r+1) = min_{r'>=r+1} ... If p_r = p_{r+1}, then m p_r / r vs m p_{r+1}/(r+1): m/r > m/(r+1), so BH(r) <= BH(r+1)? Since BH(r) includes term m p_r/r and BH(r+1) includes terms from r+1; BH(r) could be less than BH(r+1) due to other terms? Suppose p_r=p_{r+1}=0.5, m=10, r=5: term m p/r = 1; BH(r) = min over >=5. BH(r+1)=min over >=6. Could BH(r) < BH(r+1) while p equal? BH(r) includes terms that BH(r+1) also includes plus term r. Adding term can only decrease min. So BH(r) <= BH(r+1) always, but with equal p they might differ? Example p sorted: [0.1, 0.5,0.5,0.9], m=4. BH(2)=min(4*0.5/2=1, 4*0.5/3=0.667, 4*0.9/4=0.9)=0.667; BH(3)=min(4*0.5/3=0.667,0.9)=0.667. equal. Since cumulative min, equal p values: suppose p_r=p_{r+1}=x. BH(r) includes m*x/r which is > m*x/(r+1); the min over >=r may be achieved at later rank (not r) because later ranks have smaller multiplier? Wait multipliers m/r' decrease with r', so for x, larger rank gives smaller value. Thus for the pair, BH(r) <= m*x/r but likely equals the min at some later rank too, so equal. But what if the minimum over >= r is achieved at rank r itself due to later ranks having huge p? Then BH(r) = m x/r. BH(r+1) = min over >=r+1, which doesn't include rank r, so could be larger, e.g., m=3, p=[x=0.05, y=0.9, z=0.99]. BH(1)=min(3*0.05/1=0.15, 3*0.9/2=1.35, 3*0.99/3=0.99)=0.15. BH(2)=min(1.35,0.99)=0.99. Ties? p1 not tied with p2 here. If p1=p2=0.05 and p3=0.99: BH(1)=min(0.15, 3*0.05/2=0.075, 0.99)=0.075. BH(2)=min(0.075,0.99)=0.075. equal. Because later equal gives smaller multiplier. In general, for equal p values at ranks r<r+1, the term at r+1 (m x/(r+1)) is smaller than term at r (m x/r), so the minimum over >=r is <= BH(r+1)'s min? Actually BH(r+1) includes term r+1; BH(r) includes all terms BH(r+1) has plus term r which is larger than term r+1? term r = m x/r > m x/(r+1) = term r+1. So min over >=r = min(min over >=r+1, term r) = min(BH(r+1), larger term) = BH(r+1). Thus BH(r) = BH(r+1). Good, ties equal automatically via cumulative min with sorted ascending? Need ensure sorted order among ties doesn't matter: if ties equal p, any order, cumulative min gives same. Yes.

Holm ties: cumulative max from left. For equal p at ranks r, r+1: Holm(r)=max over <=r of (m-r'+1) p_r'. Terms decrease with r'. For equal x at r and r+1: term r = (m-r+1)x > term r+1 = (m-r)x. Cumulative max over <=r includes larger term at r, so Holm(r) >= term r > term r+1. But Holm(r+1) = max over <=r+1 includes term r, so same max, equal. Good.

Implementation: p is numpy array. finite mask = np.isfinite(
[round 1 thinking]
We need implement adjust_pvalues(p) returning tuple of two float64 arrays BH and Holm, same shape. Need handle NaN/inf: ignore non-finite entries, leave NaN in outputs at same positions; clip finite p to [0,1]; m number finite entries. Sorted finite values ascending. BH formula: for sorted ascending p_(1..m), BH adjusted: min over r'>=r of m*p_(r')/r'. Equivalently cumulative minimum from largest rank backwards. Holm: max over r'<=r of (m-r'+1)*p_(r'), cumulative max from smallest rank forward. Both capped at 1, ties equal. Return arrays same shape. Empty and all-NaN return arrays NaNs. Support non-contiguous input (i.e., arrays may be non-contiguous views; operations should work). Preserve inputs (no modification). Double precision.

Potential pitfalls: NaN comparisons; finite includes -inf? Non-finite: inf and nan. Clip finite p to [0,1]: so negative finite -> 0, >1 ->1.

Need sorted order with ties: sorting stable? Ties must receive equal adjusted values. BH cumulative min ensures ties equal? If sorted values tie at adjacent positions, cumulative min from right: for BH at rank r with p equal to next... Actually ties receive equal adjusted values guaranteed by cumulative computations? Let's verify: BH values are computed from sorted list with ties in arbitrary order among equal values; cumulative min ensures monotonic nondecreasing BH. For equal p at ranks r and r+1, BH(r) = min_{r'>=r} m p_r'/r', BH(r+1) = min_{r'>=r+1} ... If p_r = p_{r+1}, then m p_r / r vs m p_{r+1}/(r+1): m/r > m/(r+1), so BH(r) <= BH(r+1)? Since BH(r) includes term m p_r/r and BH(r+1) includes terms from r+1; BH(r) could be less than BH(r+1) due to other terms? Suppose p_r=p_{r+1}=0.5, m=10, r=5: term m p/r = 1; BH(r) = min over >=5. BH(r+1)=min over >=6. Could BH(r) < BH(r+1) while p equal? BH(r) includes terms that BH(r+1) also includes plus term r. Adding term can only decrease min. So BH(r) <= BH(r+1) always, but with equal p they might differ? Example p sorted: [0.1, 0.5,0.5,0.9], m=4. BH(2)=min(4*0.5/2=1, 4*0.5/3=0.667, 4*0.9/4=0.9)=0.667; BH(3)=min(4*0.5/3=0.667,0.9)=0.667. equal. Since cumulative min, equal p values: suppose p_r=p_{r+1}=x. BH(r) includes m*x/r which is > m*x/(r+1); the min over >=r may be achieved at later rank (not r) because later ranks have smaller multiplier? Wait multipliers m/r' decrease with r', so for x, larger rank gives smaller value. Thus for the pair, BH(r) <= m*x/r but likely equals the min at some later rank too, so equal. But what if the minimum over >= r is achieved at rank r itself due to later ranks having huge p? Then BH(r) = m x/r. BH(r+1) = min over >=r+1, which doesn't include rank r, so could be larger, e.g., m=3, p=[x=0.05, y=0.9, z=0.99]. BH(1)=min(3*0.05/1=0.15, 3*0.9/2=1.35, 3*0.99/3=0.99)=0.15. BH(2)=min(1.35,0.99)=0.99. Ties? p1 not tied with p2 here. If p1=p2=0.05 and p3=0.99: BH(1)=min(0.15, 3*0.05/2=0.075, 0.99)=0.075. BH(2)=min(0.075,0.99)=0.075. equal. Because later equal gives smaller multiplier. In general, for equal p values at ranks r<r+1, the term at r+1 (m x/(r+1)) is smaller than term at r (m x/r), so the minimum over >=r is <= BH(r+1)'s min? Actually BH(r+1) includes term r+1; BH(r) includes all terms BH(r+1) has plus term r which is larger than term r+1? term r = m x/r > m x/(r+1) = term r+1. So min over >=r = min(min over >=r+1, term r) = min(BH(r+1), larger term) = BH(r+1). Thus BH(r) = BH(r+1). Good, ties equal automatically via cumulative min with sorted ascending? Need ensure sorted order among ties doesn't matter: if ties equal p, any order, cumulative min gives same. Yes.

Holm ties: cumulative max from left. For equal p at ranks r, r+1: Holm(r)=max over <=r of (m-r'+1) p_r'. Terms decrease with r'. For equal x at r and r+1: term r = (m-r+1)x > term r+1 = (m-r)x. Cumulative max over <=r includes larger term at r, so Holm(r) >= term r > term r+1. But Holm(r+1) = max over <=r+1 includes term r, so same max, equal. Good.

Implementation: p is numpy array. finite mask = np.isfinite(
>>> import numpy as np

def adjust_pvalues(p):
    """Benjamini-Hochberg and Holm adjusted p-values.

    O(m log m) time and O(m) extra memory, where m is the number of finite
    entries; sorting (m log m) dominates. All arithmetic is float64.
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
    # BH: cumulative minimum from the largest rank downwards
    bh_sorted = m * s / ranks
    bh_sorted = np.minimum.accumulate(bh_sorted[::-1])[::-1]
    np.minimum(bh_sorted, 1.0, out=bh_sorted)
    # Holm: cumulative maximum from the smallest rank upwards
    holm_sorted = np.maximum.accumulate((m - ranks + 1.0) * s)
    np.minimum(holm_sorted, 1.0, out=holm_sorted)
    # Map sorted results back to original finite positions
    bh[finite] = np.empty(m); bh[finite][order] = bh_sorted
    holm[finite] = np.empty(m); holm[finite][order] = holm_sorted
    return bh, holm

# --- reference implementation (slow, loops) ---
def ref(p):
    arr = np.asarray(p, dtype=np.float64)
    finite = np.isfinite(arr)
    vals = np.clip(arr[finite], 0.0, 1.0)
    m = vals.size
    ob = np.full(arr.shape, np.nan); oh = np.full(arr.shape, np.nan)
    if m == 0:
        return ob, oh
    s = sorted(vals)
    bh = np.empty(m); h = np.empty(m)
    for r in range(m):
        bh[r] = min(m * s[k] / (k + 1) for k in range(r, m))
    run = 0.0
    for r in range(m):
        run = max(run, (m - r) * s[r])
        h[r] = run
    bh = np.minimum(bh, 1.0); h = np.minimum(h, 1.0)
    order = np.argsort(vals, kind="stable")
    rb = np.empty(m); rh = np.empty(m)
    rb[order] = bh; rh[order] = h
    ob[finite] = rb; oh[finite] = rh
    return ob, oh

rng = np.random.default_rng(0)
for trial in range(2000):
    n = rng.integers(0, 12)
    x = rng.uniform(-0.3, 1.3, size=n)
    # sprinkle NaN/inf and ties
    for i in range(n):
        r = rng.random()
        if r < 0.15: x[i] = np.nan
        elif r < 0.25: x[i] = np.inf
        elif r < 0.30: x[i] = -np.inf
        elif r < 0.40: x[i] = rng.choice([0.0, 0.25, 0.5, 0.75, 1.0])
    bh, h = adjust_pvalues(x)
    rb, rh = ref(x)
    assert bh.shape == np.asarray(x).shape and h.shape == rb.shape
    assert np.array_equal(np.isnan(bh), np.isnan(rb)), (x, bh, rb)
    assert np.array_equal(np.isnan(h), np.isnan(rh))
    ok = np.isfinite(bh)
    assert np.allclose(bh[ok], rb[ok], rtol=0, atol=1e-15)
    ok = np.isfinite(h)
    assert np.allclose(h[ok], rh[ok], rtol=0, atol=1e-15)
    assert np.all((bh >= 0) & (bh <= 1)) and np.all((h >= 0) & (h <= 1))
print("random tests passed")

# edge cases
for x in ([], [np.nan], [np.inf, -np.inf], [np.nan, np.nan]):
    b, h = adjust_pvalues(x)
    assert np.all(np.isnan(b)) and np.all(np.isnan(h)), x
print("empty/all-NaN passed")

# non-contiguous input + preservation of original
base = np.array([0.01, np.nan, 0.02, np.inf, 0.03, 0.04])
view = base[::2]
orig = view.copy()
b, h = adjust_pvalues(view)
assert np.array_equal(view, orig)
assert b.shape == (3,) and h.shape == (3,)
print("non-contiguous passed:", b, h)

# ties equal, monotonicity, clipping
x = np.array([0.5, 0.5, 0.0, 2.0, -1.0, np.nan])
b, h = adjust_pvalues(x)
print("ties x:", x, "-> BH:", b, "Holm:", h)
assert b[0] == b[1] and h[0] == h[1]
print("all checks passed")
Traceback (most recent call last):
  File "/Users/bulat/Documents/inkling-code/repl_worker.py", line 37, in run
    exec(compile(ast.Module(body=head, type_ignores=[]),
  File "<repl>", line 73, in <module>
AssertionError

[error raised]

[system: 9 of 10 assistant turns left; 76 of 900 s budget used]
--- round 2 thinking
Assertion failed at line 73, which is likely the ties equal assertion? Let's count lines. Line 73 in the code: let me count. The failing assert is probably `assert np.all((bh >= 0) & (bh <= 1)) ...`? Wait NaN comparisons: (bh >= 0) is False for NaN, (bh <=1) False, so `&` False → np.all False when NaN present! That's the bug in the test, not the function. Indeed for arrays containing NaN, comparison yields False. So assertion fails. Let me fix test: only check finite entries.

Line 73: `assert np.all((bh >= 0) & (bh <= 1)) and ...` yes. Fix test and rerun.
[round 2 thinking]
Assertion failed at line 73, which is likely the ties equal assertion? Let's count lines. Line 73 in the code: let me count. The failing assert is probably `assert np.all((bh >= 0) & (bh <= 1)) ...`? Wait NaN comparisons: (bh >= 0) is False for NaN, (bh <=1) False, so `&` False → np.all False when NaN present! That's the bug in the test, not the function. Indeed for arrays containing NaN, comparison yields False. So assertion fails. Let me fix test: only check finite entries.

Line 73: `assert np.all((bh >= 0) & (bh <= 1)) and ...` yes. Fix test and rerun.
>>> import numpy as np

def adjust_pvalues(p):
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
    bh_sorted = m * s / ranks
    bh_sorted = np.minimum.accumulate(bh_sorted[::-1])[::-1]
    np.minimum(bh_sorted, 1.0, out=bh_sorted)
    holm_sorted = np.maximum.accumulate((m - ranks + 1.0) * s)
    np.minimum(holm_sorted, 1.0, out=holm_sorted)
    bh[finite] = np.empty(m); bh[finite][order] = bh_sorted
    holm[finite] = np.empty(m); holm[finite][order] = holm_sorted
    return bh, holm

def ref(p):
    arr = np.asarray(p, dtype=np.float64)
    finite = np.isfinite(arr)
    vals = np.clip(arr[finite], 0.0, 1.0)
    m = vals.size
    ob = np.full(arr.shape, np.nan); oh = np.full(arr.shape, np.nan)
    if m == 0:
        return ob, oh
    s = sorted(vals)
    bh = np.empty(m); h = np.empty(m)
    for r in range(m):
        bh[r] = min(m * s[k] / (k + 1) for k in range(r, m))
    run = 0.0
    for r in range(m):
        run = max(run, (m - r) * s[r])
        h[r] = run
    bh = np.minimum(bh, 1.0); h = np.minimum(h, 1.0)
    order = np.argsort(vals, kind="stable")
    rb = np.empty(m); rh = np.empty(m)
    rb[order] = bh; rh[order] = h
    ob[finite] = rb; oh[finite] = rh
    return ob, oh

rng = np.random.default_rng(0)
for trial in range(5000):
    n = int(rng.integers(0, 14))
    x = rng.uniform(-0.3, 1.3, size=n)
    for i in range(n):
        r = rng.random()
        if r < 0.15: x[i] = np.nan
        elif r < 0.25: x[i] = np.inf
        elif r < 0.30: x[i] = -np.inf
        elif r < 0.45: x[i] = rng.choice([0.0, 0.25, 0.5, 0.75, 1.0])
    bh, h = adjust_pvalues(x)
    rb, rh = ref(x)
    assert bh.shape == np.asarray(x).shape and h.shape == rb.shape
    assert np.array_equal(np.isnan(bh), np.isnan(rb)), (x, bh, rb)
    assert np.array_equal(np.isnan(h), np.isnan(rh)), (x, h, rh)
    ok = np.isfinite(rb)
    assert np.allclose(bh[ok], rb[ok], rtol=0, atol=1e-15)
    assert np.allclose(h[ok], rh[ok], rtol=0, atol=1e-15)
    fb = bh[np.isfinite(bh)]
    fh = h[np.isfinite(h)]
    assert np.all((fb >= 0) & (fb <= 1)) and np.all((fh >= 0) & (fh <= 1))
print("random tests passed")

for x in ([], [np.nan], [np.inf, -np.inf], [np.nan, np.nan]):
    b, h = adjust_pvalues(x)
    assert np.all(np.isnan(b)) and np.all(np.isnan(h)), x
print("empty/all-NaN passed")

base = np.array([0.01, np.nan, 0.02, np.inf, 0.03, 0.04])
view = base[::2]
orig = view.copy()
b, h = adjust_pvalues(view)
assert np.array_equal(view, orig)
assert b.shape == (3,) and h.shape == (3,)
print("non-contiguous passed:", b, h)

x = np.array([0.5, 0.5, 0.0, 2.0, -1.0, np.nan])
b, h = adjust_pvalues(x)
print("ties x:", x, "-> BH:", b, "Holm:", h)
assert b[0] == b[1] and h[0] == h[1]

# 2-D shape preserved
x = np.array([[np.nan, 0.01], [0.02, 0.03]])
b, h = adjust_pvalues(x)
print("2D BH:\n", b, "\n2D Holm:\n", h)

# canonical example
x = np.array([0.01, 0.02, 0.03, 0.04, 0.05])
b, h = adjust_pvalues(x)
print("canonical BH:", b, "Holm:", h)
print("all checks passed")
Traceback (most recent call last):
  File "/Users/bulat/Documents/inkling-code/repl_worker.py", line 37, in run
    exec(compile(ast.Module(body=head, type_ignores=[]),
  File "<repl>", line 63, in <module>
AssertionError

[error raised]

[system: 8 of 10 assistant turns left; 98 of 900 s budget used]
--- round 3 thinking
Line 63 — which assertion? Let's count lines in the code. The assertion at line 63 might be `assert np.array_equal(np.isnan(bh), np.isnan(rb))` or the allclose. Need to debug. Possibly the reference implementation differs due to tie handling: ref uses stable argsort too. Hmm.

Potential issue: my function's assignment `bh[finite] = np.empty(m); bh[finite][order] = bh_sorted` — does `bh[finite] = np.empty(m)` then `bh[finite][order] = bh_sorted` work? `bh[finite]` is a copy (fancy indexing), assigning to it doesn't modify bh! Wait: `bh[finite] = np.empty(m)` assigns empty to bh at finite positions (first assignment works via __setitem__). Then `bh[finite][order] = bh_sorted`: `bh[finite]` creates a temporary copy; setting items on that copy does NOT modify bh. So the second assignment is lost! That's a real bug.

Indeed `bh[finite][order] = bh_sorted` does not work — boolean-index copy then integer-index setitem on the copy. So output would be NaN? No: first assignment sets bh[finite] = np.empty(m) (uninitialized garbage), then second assignment lost → garbage values. That explains assertion failure comparing values.

Fix: compute result arrays via inverse permutation and assign once: `rb = np.empty(m); rb[order] = bh_sorted; bh[finite] = rb`.

Let me fix and retest.
[round 3 thinking]
Line 63 — which assertion? Let's count lines in the code. The assertion at line 63 might be `assert np.array_equal(np.isnan(bh), np.isnan(rb))` or the allclose. Need to debug. Possibly the reference implementation differs due to tie handling: ref uses stable argsort too. Hmm.

Potential issue: my function's assignment `bh[finite] = np.empty(m); bh[finite][order] = bh_sorted` — does `bh[finite] = np.empty(m)` then `bh[finite][order] = bh_sorted` work? `bh[finite]` is a copy (fancy indexing), assigning to it doesn't modify bh! Wait: `bh[finite] = np.empty(m)` assigns empty to bh at finite positions (first assignment works via __setitem__). Then `bh[finite][order] = bh_sorted`: `bh[finite]` creates a temporary copy; setting items on that copy does NOT modify bh. So the second assignment is lost! That's a real bug.

Indeed `bh[finite][order] = bh_sorted` does not work — boolean-index copy then integer-index setitem on the copy. So output would be NaN? No: first assignment sets bh[finite] = np.empty(m) (uninitialized garbage), then second assignment lost → garbage values. That explains assertion failure comparing values.

Fix: compute result arrays via inverse permutation and assign once: `rb = np.empty(m); rb[order] = bh_sorted; bh[finite] = rb`.

Let me fix and retest.
>>> import numpy as np

def adjust_pvalues(p):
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
    bh_sorted = m * s / ranks
    bh_sorted = np.minimum.accumulate(bh_sorted[::-1])[::-1]
    np.minimum(bh_sorted, 1.0, out=bh_sorted)
    holm_sorted = np.maximum.accumulate((m - ranks + 1.0) * s)
    np.minimum(holm_sorted, 1.0, out=holm_sorted)
    rb = np.empty(m, dtype=np.float64); rb[order] = bh_sorted
    rh = np.empty(m, dtype=np.float64); rh[order] = holm_sorted
    bh[finite] = rb
    holm[finite] = rh
    return bh, holm

def ref(p):
    arr = np.asarray(p, dtype=np.float64)
    finite = np.isfinite(arr)
    vals = np.clip(arr[finite], 0.0, 1.0)
    m = vals.size
    ob = np.full(arr.shape, np.nan); oh = np.full(arr.shape, np.nan)
    if m == 0:
        return ob, oh
    s = sorted(vals)
    bh = np.empty(m); h = np.empty(m)
    for r in range(m):
        bh[r] = min(m * s[k] / (k + 1) for k in range(r, m))
    run = 0.0
    for r in range(m):
        run = max(run, (m - r) * s[r])
        h[r] = run
    bh = np.minimum(bh, 1.0); h = np.minimum(h, 1.0)
    order = np.argsort(vals, kind="stable")
    rb = np.empty(m); rh = np.empty(m)
    rb[order] = bh; rh[order] = h
    ob[finite] = rb; oh[finite] = rh
    return ob, oh

rng = np.random.default_rng(0)
for trial in range(5000):
    n = int(rng.integers(0, 14))
    x = rng.uniform(-0.3, 1.3, size=n)
    for i in range(n):
        r = rng.random()
        if r < 0.15: x[i] = np.nan
        elif r < 0.25: x[i] = np.inf
        elif r < 0.30: x[i] = -np.inf
        elif r < 0.45: x[i] = rng.choice([0.0, 0.25, 0.5, 0.75, 1.0])
    bh, h = adjust_pvalues(x)
    rb, rh = ref(x)
    assert bh.shape == np.asarray(x).shape and h.shape == rb.shape
    assert np.array_equal(np.isnan(bh), np.isnan(rb)), (x, bh, rb)
    assert np.array_equal(np.isnan(h), np.isnan(rh)), (x, h, rh)
    ok = np.isfinite(rb)
    assert np.allclose(bh[ok], rb[ok], rtol=0, atol=1e-15)
    assert np.allclose(h[ok], rh[ok], rtol=0, atol=1e-15)
    fb = bh[np.isfinite(bh)]
    fh = h[np.isfinite(h)]
    assert np.all((fb >= 0) & (fb <= 1)) and np.all((fh >= 0) & (fh <= 1))
print("random tests passed")

for x in ([], [np.nan], [np.inf, -np.inf], [np.nan, np.nan]):
    b, h = adjust_pvalues(x)
    assert np.all(np.isnan(b)) and np.all(np.isnan(h)), x
print("empty/all-NaN passed")

base = np.array([0.01, np.nan, 0.02, np.inf, 0.03, 0.04])
view = base[::2]
orig = view.copy()
b, h = adjust_pvalues(view)
assert np.array_equal(view, orig)
assert b.shape == (3,) and h.shape == (3,)
print("non-contiguous passed:", b, h)

x = np.array([0.5, 0.5, 0.0, 2.0, -1.0, np.nan])
b, h = adjust_pvalues(x)
print("ties x:", x, "-> BH:", b, "Holm:", h)
assert b[0] == b[1] and h[0] == h[1]

x = np.array([[np.nan, 0.01], [0.02, 0.03]])
b, h = adjust_pvalues(x)
print("2D BH:\n", b, "\n2D Holm:\n", h)

x = np.array([0.01, 0.02, 0.03, 0.04, 0.05])
b, h = adjust_pvalues(x)
print("canonical BH:", b, "Holm:", h)
assert np.allclose(b, [0.05]*5) and np.allclose(h, [0.05,0.08,0.09,0.09,0.09])
print("all checks passed")
random tests passed
empty/all-NaN passed
non-contiguous passed: [0.03 0.03 0.03] [0.03 0.04 0.04]
ties x: [ 0.5  0.5  0.   2.  -1.   nan] -> BH: [0.625 0.625 0.    1.    0.      nan] Holm: [ 1.  1.  0.  1.  0. nan]
2D BH:
 [[ nan 0.03]
 [0.03 0.03]] 
2D Holm:
 [[ nan 0.03]
 [0.04 0.04]]
canonical BH: [0.05 0.05 0.05 0.05 0.05] Holm: [0.05 0.08 0.09 0.09 0.09]
all checks passed


[system: 7 of 10 assistant turns left; 123 of 900 s budget used]
--- round 4 thinking
All tests pass. Let me double check the ties example manually: x = [0.5, 0.5, 0.0, 2.0, -1.0, nan]. Finite: [0.5,0.5,0.0,2.0,-1.0], clipped to [0,1]: [0.5,0.5,0.0,1.0,0.0]. m=5. Sorted: [0.0,0.0,0.5,0.5,1.0]. BH: ranks 1..5: 5*0/1=0, 5*0/2=0, 5*0.5/3=0.8333, 5*0.5/4=0.625, 5*1/5=1. cummin from right: [0,0,0.625,0.625,1]. Holm: (m-r'+1)p: 5*0=0, 4*0=0, 3*0.5=1.5, 2*0.5=1, 1*1=1; cummax: [0,0,1.5,1.5,1] cap 1 → [0,0,1,1,1]. Assign back: original positions 0:0.5→rank3 BH 0.625, Holm 1; 1:0.5→rank4 BH 0.625 Holm 1; 2:0.0→rank1 0,0; 3:2.0→clip 1→rank5 BH 1 Holm 1; 4:-1→clip 0→rank? sorted has two 0.0 from indices 2 and 4. Ties: stable argsort order among equal values... sorted = vals[order]; both zeros. BH both 0, Holm both 0. Output shows [0.625,0.625,0,1,0] — index 4 is 0. Good. NaN → nan. Correct.

Non-contiguous: base[::2] = [0.01, 0.02, 0.03], m=3. Sorted [0.01,0.02,0.03]. BH: 3*0.01=0.03, 3*0.02/2=0.03, 3*0.03/3=0.03 → all 0.03. Holm: 3*0.01=0.03, max(0.03, 2*0.02=0.04)=0.04, max(0.04,0.03)=0.04 → [0.03,0.04,0.04]. Output [0.03 0.03 0.03] and [0.03 0.04 0.04]. Correct.

Canonical example correct. 2D works. Input preservation verified.

One more consideration: scalar input. np.asarray(0.5) → 0-d array. finite = np.isfinite → 0-d bool. p[finite] → shape (1,). m=1. bh shape () — assigning bh[finite] = rb: boolean mask indexing on 0-d array... might work. Not required by spec ("arrays of the same shape"), but let me quickly test scalar for robustness. Also test that the function handles list input (np.asarray). And maybe check performance on large arrays? Not needed.

Also the explanation: "Explain any requested complexity or numerical guarantee in at most three sentences." The prompt says each question stands alone and to explain requested complexity in at most three sentences. I'll include a brief docstring. The final submitted code should include imports and the function.

Let me quickly test scalar input and list input, then submit.
[round 4 thinking]
All tests pass. Let me double check the ties example manually: x = [0.5, 0.5, 0.0, 2.0, -1.0, nan]. Finite: [0.5,0.5,0.0,2.0,-1.0], clipped to [0,1]: [0.5,0.5,0.0,1.0,0.0]. m=5. Sorted: [0.0,0.0,0.5,0.5,1.0]. BH: ranks 1..5: 5*0/1=0, 5*0/2=0, 5*0.5/3=0.8333, 5*0.5/4=0.625, 5*1/5=1. cummin from right: [0,0,0.625,0.625,1]. Holm: (m-r'+1)p: 5*0=0, 4*0=0, 3*0.5=1.5, 2*0.5=1, 1*1=1; cummax: [0,0,1.5,1.5,1] cap 1 → [0,0,1,1,1]. Assign back: original positions 0:0.5→rank3 BH 0.625, Holm 1; 1:0.5→rank4 BH 0.625 Holm 1; 2:0.0→rank1 0,0; 3:2.0→clip 1→rank5 BH 1 Holm 1; 4:-1→clip 0→rank? sorted has two 0.0 from indices 2 and 4. Ties: stable argsort order among equal values... sorted = vals[order]; both zeros. BH both 0, Holm both 0. Output shows [0.625,0.625,0,1,0] — index 4 is 0. Good. NaN → nan. Correct.

Non-contiguous: base[::2] = [0.01, 0.02, 0.03], m=3. Sorted [0.01,0.02,0.03]. BH: 3*0.01=0.03, 3*0.02/2=0.03, 3*0.03/3=0.03 → all 0.03. Holm: 3*0.01=0.03, max(0.03, 2*0.02=0.04)=0.04, max(0.04,0.03)=0.04 → [0.03,0.04,0.04]. Output [0.03 0.03 0.03] and [0.03 0.04 0.04]. Correct.

Canonical example correct. 2D works. Input preservation verified.

One more consideration: scalar input. np.asarray(0.5) → 0-d array. finite = np.isfinite → 0-d bool. p[finite] → shape (1,). m=1. bh shape () — assigning bh[finite] = rb: boolean mask indexing on 0-d array... might work. Not required by spec ("arrays of the same shape"), but let me quickly test scalar for robustness. Also test that the function handles list input (np.asarray). And maybe check performance on large arrays? Not needed.

Also the explanation: "Explain any requested complexity or numerical guarantee in at most three sentences." The prompt says each question stands alone and to explain requested complexity in at most three sentences. I'll include a brief docstring. The final submitted code should include imports and the function.

Let me quickly test scalar input and list input, then submit.
>>> import numpy as np
# re-use adjust_pvalues by exec'ing the definition from a file-like string
code = '''
import numpy as np

def adjust_pvalues(p):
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
    bh_sorted = m * s / ranks
    bh_sorted = np.minimum.accumulate(bh_sorted[::-1])[::-1]
    np.minimum(bh_sorted, 1.0, out=bh_sorted)
    holm_sorted = np.maximum.accumulate((m - ranks + 1.0) * s)
    np.minimum(holm_sorted, 1.0, out=holm_sorted)
    rb = np.empty(m, dtype=np.float64); rb[order] = bh_sorted
    rh = np.empty(m, dtype=np.float64); rh[order] = holm_sorted
    bh[finite] = rb
    holm[finite] = rh
    return bh, holm
'''
ns = {}
exec(code, ns)
apv = ns['adjust_pvalues']

# list input
b, h = apv([0.01, 0.02])
print("list:", b, h)
# scalar input
b, h = apv(0.5)
print("scalar:", b, h, b.shape)
# all finite large random, check monotone relation BH<=Holm? (not required) and timing
rng = np.random.default_rng(1)
x = rng.random(200000)
import time
t0 = time.time()
b, h = apv(x)
print("200k entries time: %.3f s" % (time.time() - t0))
assert np.all(np.isfinite(b)) and np.all(np.isfinite(h))
print("ok")
list: [0.02 0.02] [0.02 0.02]
scalar: 0.5 0.5 ()
200k entries time: 0.020 s
ok


[system: 6 of 10 assistant turns left; 145 of 900 s budget used]
--- round 5 thinking
All good. Final solution code with docstring explaining complexity in at most three sentences. Submit.
[round 5 thinking]
All good. Final solution code with docstring explaining complexity in at most three sentences. Submit.
```
<!-- answer -->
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