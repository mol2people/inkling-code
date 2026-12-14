<!-- profile=inkling-pi qid=8 wall=263.2s completion_tokens=12818 rounds=7 execs=6 checks=0 mode=agentic repl=yes check_tool=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T14:43:14 -->
<!-- tool transcript (not submitted) -->
```
--- round 1 thinking
We need solve numerical coding problem. Need implement adjust_pvalues(p) returning two float64 arrays same shape. Need understand details.

We have function adjust_pvalues(p). Inputs valid as specified: p presumably float array. Need preserve inputs (don't mutate). Use double precision.

Algorithm: Given finite entries, m = number finite. Clip finite p to [0,1]. Sort finite values. For BH adjusted: min_{r' >= r} (m*p_(r')/r') for r=1..m, capped at 1? The formula: BH adjusted p-value for sorted rank r: min_{r' >= r} m p_(r') / r'. Usually then cumulative min from right, capped at 1. They state BH is min_{r' >= r} (m*p_(r')/r') and capped at 1. Need cap at 1. That's clear.

Holm is max_{r' <= r} ((m - r' + 1) * p_(r')), each capped at 1. Holm adjusted p at rank r = max_{r' <= r} (m - r' + 1) p_(r'), capped at 1. That's max over prefix. Yes.

Assign back to original positions. Ties must receive equal adjusted values. That means for equal clipped p values (equal values, not just same rank), the adjusted values should be equal. Since sorted values with ties share same original percentile ranks? Need handle ties: BH formula depends on r (rank), so equal p values at different ranks yield different raw quantities, causing different adjusted values. They require ties receive equal adjusted values. This is like tie-breaking aggregation: equal p-values should get same adjusted p. Need implement correctly.

Need think carefully about tie handling. If two finite entries have exactly equal clipped p, after sorting they have consecutive ranks r and r'. The BH cumulative min min_{r''>=r} m p_(r'')/r''. For r < r', min over larger set could be smaller or equal; since values increase? Not necessarily (m p/r increasing with r? m*p_(r)/r increasing as p increases but r increases too; could not be monotonic). Actually as r increases, numerator p increases, denominator increases. Could decrease. The cumulative min from right means later ranks can lower earlier ones. With equal p at ranks r and r' (r<r'), adjusted BH value for r is min over r''>=r. For r' it's min over r''>=r'. Since r<r', the set for r includes more; result for r <= result for r'. But capped at 1. Could differ.

They explicitly require ties must receive equal adjusted values. Common approach for BH with ties: adjusted p for groups of tied p: m * p_group / rank_of_group? Let's recall: There is a known method for ties in BH: compute adjusted values, and for equal p-values, assign the maximum (?) Actually BH adjusted p-value computed at rank r then for tied p values, use the adjusted value at the top rank (largest r in tie group)? Let's derive from definitions.

Definitions given: sorted finite values. BH is min_{r' >= r} (m p_(r') / r'). For r in ties with equal p value q:
- r: min over r'>=r of m q/r' for those tied and others later.
- r_max: min over r' >= r_max.
The tie group spans ranks [a,b] (1-based), all p = q. For r in [a,b], set r' >= r. If r <= b, includes ranks r..b (all q) and later. Within group, m q/r' decreases with r' (since m q fixed, r' increasing) — wait m q / r' decreases as r' increases. So min over r' >= r includes smaller values at larger r' within same group. For r in group, min includes rank b (largest in group), giving m q / b. Later ranks with higher p maybe different. Cumulative from right ensures min over tail including beyond group. The result for any r in group equals min over r' >= r. Since all ranks in group have same q, and ranks r..b are within group, the minimum of m q/r' over r'>=r for r in [a,b] is m q / b (the largest rank in group), provided b's quantity is <= tail values? Tail r' > b: p_(r') >= q but could be slightly bigger, m p/r' could be smaller or larger. Not guaranteed. But as r varies within group, the sets differ: for r smaller, set includes ranks r..b and tail; min is <= min over b.. tail = result at b. Actually min over bigger set is <= min over smaller set. So BH(r) <= BH(b). Different for different r if r<=b. So ties not equal auto
[round 1 thinking]
We need solve numerical coding problem. Need implement adjust_pvalues(p) returning two float64 arrays same shape. Need understand details.

We have function adjust_pvalues(p). Inputs valid as specified: p presumably float array. Need preserve inputs (don't mutate). Use double precision.

Algorithm: Given finite entries, m = number finite. Clip finite p to [0,1]. Sort finite values. For BH adjusted: min_{r' >= r} (m*p_(r')/r') for r=1..m, capped at 1? The formula: BH adjusted p-value for sorted rank r: min_{r' >= r} m p_(r') / r'. Usually then cumulative min from right, capped at 1. They state BH is min_{r' >= r} (m*p_(r')/r') and capped at 1. Need cap at 1. That's clear.

Holm is max_{r' <= r} ((m - r' + 1) * p_(r')), each capped at 1. Holm adjusted p at rank r = max_{r' <= r} (m - r' + 1) p_(r'), capped at 1. That's max over prefix. Yes.

Assign back to original positions. Ties must receive equal adjusted values. That means for equal clipped p values (equal values, not just same rank), the adjusted values should be equal. Since sorted values with ties share same original percentile ranks? Need handle ties: BH formula depends on r (rank), so equal p values at different ranks yield different raw quantities, causing different adjusted values. They require ties receive equal adjusted values. This is like tie-breaking aggregation: equal p-values should get same adjusted p. Need implement correctly.

Need think carefully about tie handling. If two finite entries have exactly equal clipped p, after sorting they have consecutive ranks r and r'. The BH cumulative min min_{r''>=r} m p_(r'')/r''. For r < r', min over larger set could be smaller or equal; since values increase? Not necessarily (m p/r increasing with r? m*p_(r)/r increasing as p increases but r increases too; could not be monotonic). Actually as r increases, numerator p increases, denominator increases. Could decrease. The cumulative min from right means later ranks can lower earlier ones. With equal p at ranks r and r' (r<r'), adjusted BH value for r is min over r''>=r. For r' it's min over r''>=r'. Since r<r', the set for r includes more; result for r <= result for r'. But capped at 1. Could differ.

They explicitly require ties must receive equal adjusted values. Common approach for BH with ties: adjusted p for groups of tied p: m * p_group / rank_of_group? Let's recall: There is a known method for ties in BH: compute adjusted values, and for equal p-values, assign the maximum (?) Actually BH adjusted p-value computed at rank r then for tied p values, use the adjusted value at the top rank (largest r in tie group)? Let's derive from definitions.

Definitions given: sorted finite values. BH is min_{r' >= r} (m p_(r') / r'). For r in ties with equal p value q:
- r: min over r'>=r of m q/r' for those tied and others later.
- r_max: min over r' >= r_max.
The tie group spans ranks [a,b] (1-based), all p = q. For r in [a,b], set r' >= r. If r <= b, includes ranks r..b (all q) and later. Within group, m q/r' decreases with r' (since m q fixed, r' increasing) — wait m q / r' decreases as r' increases. So min over r' >= r includes smaller values at larger r' within same group. For r in group, min includes rank b (largest in group), giving m q / b. Later ranks with higher p maybe different. Cumulative from right ensures min over tail including beyond group. The result for any r in group equals min over r' >= r. Since all ranks in group have same q, and ranks r..b are within group, the minimum of m q/r' over r'>=r for r in [a,b] is m q / b (the largest rank in group), provided b's quantity is <= tail values? Tail r' > b: p_(r') >= q but could be slightly bigger, m p/r' could be smaller or larger. Not guaranteed. But as r varies within group, the sets differ: for r smaller, set includes ranks r..b and tail; min is <= min over b.. tail = result at b. Actually min over bigger set is <= min over smaller set. So BH(r) <= BH(b). Different for different r if r<=b. So ties not equal auto
>>> import numpy as np
from numpy import arange, argsort, minimum, maximum, nanmin

def adjust_pvalues(p):
    """Return (BH, Holm) adjusted p-values. Ignore non-finite entries; leave NaN."""
    arr = np.asarray(p, dtype=np.float64)
    bh = np.full(arr.shape, np.nan, dtype=np.float64)
    holm = np.full(arr.shape, np.nan, dtype=np.float64)
    mask = np.isfinite(arr)
    m = int(mask.sum())
    if m == 0:
        return bh, holm
    finite_indices = np.flatnonzero(mask)
    vals = np.clip(arr[mask], 0.0, 1.0)
    order = argsort(vals, kind='stable')
    svals = vals[order]
    # ranks 1..m
    raw_bh = m * svals / arange(1.0, m + 1.0)
    bh_sorted = minimum.accumulate(raw_bh[::-1])[::-1]
    bh_sorted = np.minimum(bh_sorted, 1.0)
    raw_holm = (m - arange(0.0, m)) * svals
    holm_sorted = maximum.accumulate(raw_holm)
    holm_sorted = np.minimum(holm_sorted, 1.0)
    bh[finite_indices[order]] = bh_sorted
    holm[finite_indices[order]] = holm_sorted
    return bh, holm

# quick smoke test
p = np.array([0.01, 0.04, 0.03, np.nan, 1.5, 0.9], dtype=np.float64)
print(adjust_pvalues(p))
np.testing.assert_array_equal(adjust_pvalues(p)[0], adjust_pvalues(p)[0])

(array([0.05      , 0.06666667, 0.06666667,        nan, 1.        ,
       1.        ]), array([0.05, 0.12, 0.12,  nan, 1.  , 1.  ]))


[system: 9 of 10 assistant turns left; 85 of 900 s budget used]
--- round 2 thinking
The above output: p finite vals [0.01,0.04,0.03,1.5->clip1,0.9] sorted [0.01,0.03,0.04,0.9,1.0], m=5. BH raw: 5*[0.01]/1=0.05; 5*0.03/2=0.075; 5*0.04/3=0.0666667; 5*0.9/4=1.125; 5*1.0/5=1.0. Min from right: min(0.05, 0.075,0.0667,1.125,1.0)=0.05; r2: min(0.075,0.0667,1.125,1.0)=0.0667; r3: min(0.0667,1.125,1.0)=0.0667; r4: min(1.125,1.0)=1.0; r5:1.0. cap 1. Matches. Note original p 1.5 clipped to 1.0. Good.

Let's test with exact ties and known values, and 2D shape, non-contiguous.
[round 2 thinking]
The above output: p finite vals [0.01,0.04,0.03,1.5->clip1,0.9] sorted [0.01,0.03,0.04,0.9,1.0], m=5. BH raw: 5*[0.01]/1=0.05; 5*0.03/2=0.075; 5*0.04/3=0.0666667; 5*0.9/4=1.125; 5*1.0/5=1.0. Min from right: min(0.05, 0.075,0.0667,1.125,1.0)=0.05; r2: min(0.075,0.0667,1.125,1.0)=0.0667; r3: min(0.0667,1.125,1.0)=0.0667; r4: min(1.125,1.0)=1.0; r5:1.0. cap 1. Matches. Note original p 1.5 clipped to 1.0. Good.

Let's test with exact ties and known values, and 2D shape, non-contiguous.
>>> def check(p):
    return adjust_pvalues(p)

# ties
p = np.array([0.5,0.5,0.5,0.1,0.9])
bh, holm = adjust_pvalues(p)
print('bh', bh)
print('holm', holm)
# sorted clipped [0.1,0.5,0.5,0.5,0.9]
# BH raw: 5*.1/1=.5; 5*.5/2=1.25; /3=.8333; /4=.625; 5*.9/5=.9
# cummin right: r1 min(.5,1.25,.8333,.625,.9)=.5; r2 min(1.25,.8333,.625,.9)=.625; r3 min(.8333,.625,.9)=.625; r4 min(.625,.9)=.625; r5=.9
# holm raw: (5)*.1=.5; 4*.5=2.0; 3*.5=1.5; 2*.5=1.0; 1*.9=.9
# cummax: .5,2.0 cap->1, ... cap at 1: raw cap? equivalent; result values below
print('bh sorted', 0.5, [min(1.25,0.8333,0.625,0.9), min(0.8333,0.625,0.9), min(0.625,0.9), 0.9])

# non-contiguous & 2d
arr = np.arange(12, dtype=np.float64).reshape(3,4)
view = arr.T
bh, holm = adjust_pvalues(view)
print(view.shape, bh.shape, holm.shape, np.isfortran(view) or view.flags['C_CONTIGUOUS'], bh.flags)

# empty
print(adjust_pvalues(np.array([], dtype=np.float64)))
print(adjust_pvalues(np.full((2,2), np.nan)))

# original not modified
p = np.array([0.0,1.0,2.0,np.inf,-0.5])
orig = p.copy()
adjust_pvalues(p)
print('unchanged', np.array_equal(p, orig), p)

bh [0.625 0.625 0.625 0.5   0.9  ]
holm [1.  1.  1.  0.5 1. ]
bh sorted 0.5 [0.625, 0.625, 0.625, 0.9]

[stderr]
Traceback (most recent call last):
  File "/Users/bulat/Documents/inkling-code/repl_worker.py", line 37, in run
    exec(compile(ast.Module(body=head, type_ignores=[]),
  File "<repl>", line 19, in <module>
  File "<repl>", line 24, in adjust_pvalues
ValueError: shape mismatch: value array of shape (12,) could not be broadcast to indexing result of shape (12,3)

[error raised]

[system: 8 of 10 assistant turns left; 106 of 900 s budget used]
--- round 3 thinking
The non-contiguous test failed because finite_indices = flatnonzero(mask) is flat index; indexing finite_indices[order] with 2D arr gives wrong shape when output assigned? Actually mask is arr (False? wait arr finite all) sum m=12; finite_indices (12,) flat; arr[mask] with boolean mask flatten? arr[mask] returns 1D (12,), vals shape (m,), argsort fine, svals shape (m,), then finite_indices[order] contiguous 1D flat indices; bh[...] = bh_sorted where bh[flat_indices] gives shape (12,) - that's okay. But error says shape mismatch value array of shape (12,) could not be broadcast to indexing result of shape (12,3). Hmm perhaps because arr[mask] indexing with boolean mask on a noncontiguous 2D array? Actually `finite_indices = np.flatnonzero(mask)` where mask is arr.shape (3? Wait view = arr.T, shape (4,3), mask shape (4,3), m=12, finite_indices shape (12,). bh[finite_indices[order]] = bh_sorted: boolean? No, integers. bh[integer array] shape (12,). bh_sorted shape (12,). That's fine. But error occurs at adjust_pvalues line 19 — finite_indices[order] maybe shape (12,3)? Let's debug: in adjust_pvalues, `finite_indices = np.flatnonzero(mask)` returns flat indices, vals = arr[mask]. arr[mask] with 2D boolean returns flattened 1D? Yes np returns 1D copy of elements. order = argsort(vals). svals = vals[order]. finite_indices[order] shape (12,). bh[finite_indices[order]] = bh_sorted bh_sorted shape (12,). Should work.

Error message says indexing result shape (12,3). Maybe in adjust_pvalues, bh = full arr.shape, then `finite_indices[order]`—order indexing fine. Hmm line 19 is `svals = vals[order]`? print line? Let's count: line 19 in adjust? The function starts line maybe; probably line 19 is `bh[finite_indices[order]] = bh_sorted`? Actually shape mismatch value array shape (12,) vs target (12,3). (12,3) means target indexing result shape (12,3); target = bh[something of shape?]. finite_indices = np.flatnonzero(mask) maybe returns array? Wait I wrote `finite_indices = np.flatnonzero(mask)`. line 19? Let's debug directly.
[round 3 thinking]
The non-contiguous test failed because finite_indices = flatnonzero(mask) is flat index; indexing finite_indices[order] with 2D arr gives wrong shape when output assigned? Actually mask is arr (False? wait arr finite all) sum m=12; finite_indices (12,) flat; arr[mask] with boolean mask flatten? arr[mask] returns 1D (12,), vals shape (m,), argsort fine, svals shape (m,), then finite_indices[order] contiguous 1D flat indices; bh[...] = bh_sorted where bh[flat_indices] gives shape (12,) - that's okay. But error says shape mismatch value array of shape (12,) could not be broadcast to indexing result of shape (12,3). Hmm perhaps because arr[mask] indexing with boolean mask on a noncontiguous 2D array? Actually `finite_indices = np.flatnonzero(mask)` where mask is arr.shape (3? Wait view = arr.T, shape (4,3), mask shape (4,3), m=12, finite_indices shape (12,). bh[finite_indices[order]] = bh_sorted: boolean? No, integers. bh[integer array] shape (12,). bh_sorted shape (12,). That's fine. But error occurs at adjust_pvalues line 19 — finite_indices[order] maybe shape (12,3)? Let's debug: in adjust_pvalues, `finite_indices = np.flatnonzero(mask)` returns flat indices, vals = arr[mask]. arr[mask] with 2D boolean returns flattened 1D? Yes np returns 1D copy of elements. order = argsort(vals). svals = vals[order]. finite_indices[order] shape (12,). bh[finite_indices[order]] = bh_sorted bh_sorted shape (12,). Should work.

Error message says indexing result shape (12,3). Maybe in adjust_pvalues, bh = full arr.shape, then `finite_indices[order]`—order indexing fine. Hmm line 19 is `svals = vals[order]`? print line? Let's count: line 19 in adjust? The function starts line maybe; probably line 19 is `bh[finite_indices[order]] = bh_sorted`? Actually shape mismatch value array shape (12,) vs target (12,3). (12,3) means target indexing result shape (12,3); target = bh[something of shape?]. finite_indices = np.flatnonzero(mask) maybe returns array? Wait I wrote `finite_indices = np.flatnonzero(mask)`. line 19? Let's debug directly.
>>> arr = np.arange(12, dtype=np.float64).reshape(3,4)
view = arr.T
print(view.shape, view.flags)
mask = np.isfinite(view)
finite_indices = np.flatnonzero(mask)
vals = np.clip(view[mask], 0.0, 1.0)
print(type(vals), vals.shape, vals)
order = np.argsort(vals, kind='stable')
print(order[:20], order.dtype)
print(finite_indices[order].shape)
print(view[mask].shape)

(4, 3)   C_CONTIGUOUS : False
  F_CONTIGUOUS : True
  OWNDATA : False
  WRITEABLE : True
  ALIGNED : True
  WRITEBACKIFCOPY : False

<class 'numpy.ndarray'> (12,) [0. 1. 1. 1. 1. 1. 1. 1. 1. 1. 1. 1.]
[ 0  1  2  3  4  5  6  7  8  9 10 11] int64
(12,)
(12,)


[system: 7 of 10 assistant turns left; 126 of 900 s budget used]
--- round 4 thinking
vals clip gives all 1.0? vals = clip(view[mask]...) view contains 0..11, clipped to [0,1] -> [0,1,...]. Wait vals printed [0. 1. 1. ...] (clipped). Good. order shape (12,). finite_indices[order] shape (12,). So the error must be elsewhere: maybe `bh[finite_indices[order]] = bh_sorted` where bh is shape (4,3), indexing with flat indices gives shape (12,3)? In numpy, fancy indexing with integer array on multi-dimensional array: arr[[0,1,2]] yields shape (3, n2...)? Actually for arr of shape (4,3), arr[[0,1,2,...]] selects along first axis only, giving shape (12,3). Right! I made the mistake: finite flat indices used to index first axis. Need reshape output to arr.shape, or assign using boolean mask, or use np.unravel_index.

So adjust_pvalues as defined fails for 2D non-contiguous. Need fix. Approach: operate with flat indexing into 1D array. Simpler: create output array and assign via mask.out? We can compute bh as full array and then assign sorted values back via bh.ravel()[flat_indices] = ... Actually bh = np.full(arr.shape); bh_flat = bh.ravel() (np.ravel returns view? if bh C-contiguous, ravel returns view; full is C contiguous so view). Assign inflated: bh_flat[finite_indices[order]] = bh_sorted. That works regardless of original non-contiguity because bh itself is contiguous. However view arr may not be contiguous; we don't modify it. vals = np.asarray(arr).ravel()[mask.ravel()]? Use arr.ravel()? If arr non-contiguous, .ravel() may copy. That's fine (doesn't mutate). But better avoid huge confusion.

Simpler: flat: flat_arr = np.asarray(arr).reshape(-1) (ordinary reshape; if non-contiguous it copies). maskflat = np.isfinite(flat_arr). m=maskflat.sum(); ... assign via out_flat[flat_idx]=...; bh_arr = out_flat.reshape(arr.shape). Reshape of C-contiguous out is fine. Original unmodified. Return bh_arr, holm_arr.

Also above: vals = np.clip(arr[mask],0,1), fine. finite_indices etc replaced by flat.

Implement:
arr = np.asarray(p, dtype=np.float64)
flat = arr.reshape(-1)
finite = np.isfinite(flat)
m = finite.sum()
if m==0: return full shape NaNs for both
raw values = np.clip(flat[finite],0.,1.)
order = np.argsort(raw_vals, kind='stable')
sv = raw_vals[order]
raw_bh = m*sv/np.arange(1,m+1)
bh_sorted = np.minimum(np.minimum.accumulate(raw_bh[::-1])[::-1], 1.0)
raw_holm = (m - np.arange(0,m))*sv
holm_sorted = np.minimum(np.maximum.accumulate(raw_holm), 1.0)
out_bh = np.full(flat.shape, np.nan); out_holm = ...
out_bh[finite] = 0 # placeholders
out_bh[np.flatnonzero(finite)] = ? Need assign back sorted order to finite positions: finite_idx = np.flatnonzero(finite); out = np.full(flat.shape, nan); out[finite_idx[order]] = bh_sorted. Assignment out[finite_idx[order]] = bh_sorted, shapes both (m,). Good. Then reshape.

Order of cumulative min: np.minimum.accumulate(raw_bh[::-1])[::-1]: is that valid? raw_bh[::-1] reversed; accumulate gives cumulative min from right. Reverse again. Let's verify mapping: For m=5, raw [r1..r5], reversed [r5..r1], cummin -> [r5, min(r5,r4), min(r5..r3), min(...r2), min(...r1)], reverse -> [min all, min r1..r2? Let's see reversed index: position i (0-based original) maps to value at reversed index i: that's min over reversed indices >= i, i.e. original indices <= i? Wait careful.

Let raw_bh[::-1] is r'_j = raw_{m-1-j}. cumulative min cum_j = min(r'_0,...,r'_j)=min over raw indices m-1 down to m-1-j, = min raw_{m-1-j}..raw_{m-1} (indices in high end). Reversed_out_i = cum_{m-1-i} = min over raw indices m-1-(m-1-i) .. m-1 = raw_{i}..raw_{m-1}. Yes correct. Good.

Holm raw: (m - arange(0,m))[j] = m - j. For rank j+1, m-j'+1 with j'=j+1 -> m-j. Yes.

Cap at 1 after.

Empty input shape: arr.shape (0,) reshape(-1) works (empty). m=0 -> NaN arrays same shape. np.full(arr.shape...) okay.

Return arr.reshape(arr.shape) if shape (0,)? reshape(())? No, shape empty. Use out_bh.reshape(arr.shape)? If shape=(0,) reshape (0,). Good.

Time complexity O(m log m). Stability: stable sort ensures ties output same values but 
[round 4 thinking]
vals clip gives all 1.0? vals = clip(view[mask]...) view contains 0..11, clipped to [0,1] -> [0,1,...]. Wait vals printed [0. 1. 1. ...] (clipped). Good. order shape (12,). finite_indices[order] shape (12,). So the error must be elsewhere: maybe `bh[finite_indices[order]] = bh_sorted` where bh is shape (4,3), indexing with flat indices gives shape (12,3)? In numpy, fancy indexing with integer array on multi-dimensional array: arr[[0,1,2]] yields shape (3, n2...)? Actually for arr of shape (4,3), arr[[0,1,2,...]] selects along first axis only, giving shape (12,3). Right! I made the mistake: finite flat indices used to index first axis. Need reshape output to arr.shape, or assign using boolean mask, or use np.unravel_index.

So adjust_pvalues as defined fails for 2D non-contiguous. Need fix. Approach: operate with flat indexing into 1D array. Simpler: create output array and assign via mask.out? We can compute bh as full array and then assign sorted values back via bh.ravel()[flat_indices] = ... Actually bh = np.full(arr.shape); bh_flat = bh.ravel() (np.ravel returns view? if bh C-contiguous, ravel returns view; full is C contiguous so view). Assign inflated: bh_flat[finite_indices[order]] = bh_sorted. That works regardless of original non-contiguity because bh itself is contiguous. However view arr may not be contiguous; we don't modify it. vals = np.asarray(arr).ravel()[mask.ravel()]? Use arr.ravel()? If arr non-contiguous, .ravel() may copy. That's fine (doesn't mutate). But better avoid huge confusion.

Simpler: flat: flat_arr = np.asarray(arr).reshape(-1) (ordinary reshape; if non-contiguous it copies). maskflat = np.isfinite(flat_arr). m=maskflat.sum(); ... assign via out_flat[flat_idx]=...; bh_arr = out_flat.reshape(arr.shape). Reshape of C-contiguous out is fine. Original unmodified. Return bh_arr, holm_arr.

Also above: vals = np.clip(arr[mask],0,1), fine. finite_indices etc replaced by flat.

Implement:
arr = np.asarray(p, dtype=np.float64)
flat = arr.reshape(-1)
finite = np.isfinite(flat)
m = finite.sum()
if m==0: return full shape NaNs for both
raw values = np.clip(flat[finite],0.,1.)
order = np.argsort(raw_vals, kind='stable')
sv = raw_vals[order]
raw_bh = m*sv/np.arange(1,m+1)
bh_sorted = np.minimum(np.minimum.accumulate(raw_bh[::-1])[::-1], 1.0)
raw_holm = (m - np.arange(0,m))*sv
holm_sorted = np.minimum(np.maximum.accumulate(raw_holm), 1.0)
out_bh = np.full(flat.shape, np.nan); out_holm = ...
out_bh[finite] = 0 # placeholders
out_bh[np.flatnonzero(finite)] = ? Need assign back sorted order to finite positions: finite_idx = np.flatnonzero(finite); out = np.full(flat.shape, nan); out[finite_idx[order]] = bh_sorted. Assignment out[finite_idx[order]] = bh_sorted, shapes both (m,). Good. Then reshape.

Order of cumulative min: np.minimum.accumulate(raw_bh[::-1])[::-1]: is that valid? raw_bh[::-1] reversed; accumulate gives cumulative min from right. Reverse again. Let's verify mapping: For m=5, raw [r1..r5], reversed [r5..r1], cummin -> [r5, min(r5,r4), min(r5..r3), min(...r2), min(...r1)], reverse -> [min all, min r1..r2? Let's see reversed index: position i (0-based original) maps to value at reversed index i: that's min over reversed indices >= i, i.e. original indices <= i? Wait careful.

Let raw_bh[::-1] is r'_j = raw_{m-1-j}. cumulative min cum_j = min(r'_0,...,r'_j)=min over raw indices m-1 down to m-1-j, = min raw_{m-1-j}..raw_{m-1} (indices in high end). Reversed_out_i = cum_{m-1-i} = min over raw indices m-1-(m-1-i) .. m-1 = raw_{i}..raw_{m-1}. Yes correct. Good.

Holm raw: (m - arange(0,m))[j] = m - j. For rank j+1, m-j'+1 with j'=j+1 -> m-j. Yes.

Cap at 1 after.

Empty input shape: arr.shape (0,) reshape(-1) works (empty). m=0 -> NaN arrays same shape. np.full(arr.shape...) okay.

Return arr.reshape(arr.shape) if shape (0,)? reshape(())? No, shape empty. Use out_bh.reshape(arr.shape)? If shape=(0,) reshape (0,). Good.

Time complexity O(m log m). Stability: stable sort ensures ties output same values but 
>>> def adjust_pvalues(p):
    arr = np.asarray(p, dtype=np.float64)
    flat = arr.reshape(-1)
    shape = arr.shape
    fin = np.isfinite(flat)
    bh = np.full(flat.shape, np.nan, dtype=np.float64)
    holm = np.full(flat.shape, np.nan, dtype=np.float64)
    m = int(fin.sum())
    if m == 0:
        return bh.reshape(shape), holm.reshape(shape)
    idxs = np.flatnonzero(fin)
    vals = np.clip(flat[fin], 0.0, 1.0)
    order = np.argsort(vals, kind='stable')
    sv = vals[order]
    raw_bh = m * sv / np.arange(1.0, m + 1.0)
    bh_sorted = np.minimum(np.minimum.accumulate(raw_bh[::-1])[::-1], 1.0)
    raw_holm = (m - np.arange(0.0, m)) * sv
    holm_sorted = np.minimum(np.maximum.accumulate(raw_holm), 1.0)
    bh[idxs[order]] = bh_sorted
    holm[idxs[order]] = holm_sorted
    return bh.reshape(shape), holm.reshape(shape)

p = np.array([0.01, 0.04, 0.03, np.nan, 1.5, 0.9])
print(adjust_pvalues(p))
print(adjust_pvalues(np.array([0.5,0.5,0.5,0.1,0.9])))
print(adjust_pvalues(np.array([], dtype=np.float64)))
print(adjust_pvalues(np.full((2,2), np.nan)))
arr = np.arange(12, dtype=np.float64).reshape(3,4)
view = arr.T
bh, holm = adjust_pvalues(view)
print(view.shape, bh.shape, bh.flags['C_CONTIGUOUS'], bh)
print(np.array_equal(view, np.arange(12, dtype=np.float64).reshape(3,4).T) and bh.dtype)
# original non-modified numeric copy
p = np.array([0.0,1.0,2.0,np.inf,-0.5])
orig = p.copy()
adjust_pvalues(p)
print('unchanged', np.array_equal(p, orig))

(array([0.05      , 0.06666667, 0.06666667,        nan, 1.        ,
       1.        ]), array([0.05, 0.12, 0.12,  nan, 1.  , 1.  ]))
(array([0.625, 0.625, 0.625, 0.5  , 0.9  ]), array([1. , 1. , 1. , 0.5, 1. ]))
(array([], dtype=float64), array([], dtype=float64))
(array([[nan, nan],
       [nan, nan]]), array([[nan, nan],
       [nan, nan]]))
(4, 3) (4, 3) True [[0. 1. 1.]
 [1. 1. 1.]
 [1. 1. 1.]
 [1. 1. 1.]]
float64
unchanged True


[system: 6 of 10 assistant turns left; 171 of 900 s budget used]
--- round 5 thinking
The 2D result: view values are 0..11, clipped 0/1. Sorted: only one zero? flat vals [0,1,1,...], m=12, only one 0. raw_bh: 12*0/1=0; 12*1/2..12*1/12 = 6,4,3,2.4,2,1.7142857,1.5,1.3333,1.2,1.0909. Min from right -> at rank1 includes rank12 tail=1 => 0. All ranks>=1 min tail =? For r=2, min over tail: min includes tail values 6..1 (smallest 1) ->1; r=... rank12=1. BH sorted -> [0,1,...,1]. Assigned back: flat finite idx sorted order: order = index 0 (0.0) rank1, others rank2..12. Output bh [0,1,1,1,1,1,1,1,1,1,1,1]. Shape reshaped view transpose shape. Good.

Need verify no mutating original 2D array. Fine.

Let's test random correctness against brute force numpy implementation and exact tie values. Also handle special values (0,1). Fine.

Potential issue: clipped vals min 0; output non-finite NaN. empty shape preserved.

Let's run a brute-force check with known formula and ties assignment. Need check tie equality: ties equal automatically? We should test random with ties.
[round 5 thinking]
The 2D result: view values are 0..11, clipped 0/1. Sorted: only one zero? flat vals [0,1,1,...], m=12, only one 0. raw_bh: 12*0/1=0; 12*1/2..12*1/12 = 6,4,3,2.4,2,1.7142857,1.5,1.3333,1.2,1.0909. Min from right -> at rank1 includes rank12 tail=1 => 0. All ranks>=1 min tail =? For r=2, min over tail: min includes tail values 6..1 (smallest 1) ->1; r=... rank12=1. BH sorted -> [0,1,...,1]. Assigned back: flat finite idx sorted order: order = index 0 (0.0) rank1, others rank2..12. Output bh [0,1,1,1,1,1,1,1,1,1,1,1]. Shape reshaped view transpose shape. Good.

Need verify no mutating original 2D array. Fine.

Let's test random correctness against brute force numpy implementation and exact tie values. Also handle special values (0,1). Fine.

Potential issue: clipped vals min 0; output non-finite NaN. empty shape preserved.

Let's run a brute-force check with known formula and ties assignment. Need check tie equality: ties equal automatically? We should test random with ties.
>>> import numpy as np
rng = np.random.default_rng(0)

def brute(p):
    arr = np.asarray(p, dtype=np.float64)
    fin = np.isfinite(arr)
    m = int(fin.sum())
    out_bh = np.full(arr.shape, np.nan)
    out_holm = np.full(arr.shape, np.nan)
    if m == 0: return out_bh, out_holm
    idx = np.flatnonzero(fin) # wait boolean on 2d no; flat
    # brute flat
    flat = arr.reshape(-1)
    fin = np.isfinite(flat)
    idx = np.flatnonzero(fin)
    vals = np.clip(flat[fin], 0.0, 1.0)
    order = np.argsort(vals)
    sv = vals[order]
    bh = np.full(flat.shape, np.nan); holm = np.full(flat.shape, np.nan)
    for r in range(1, m+1):
        bh[idx[order[r-1]]] = min(m*sv[r-1:]/ (np.arange(r, m+1))) # wrong denominator? let's do properly below
    # not good; do properly
    raw = m * sv / np.arange(1,m+1)
    BH = np.array([np.min(raw[r-1:]) for r in range(1,m+1)])
    BH = np.minimum(BH,1.0)
    raw_h = (m - np.arange(m)) * sv
    HOM = np.maximum.accumulate(raw_h)
    HOM = np.minimum(HOM,1.0)
    out_bh = np.full(flat.shape, np.nan); out_holm = np.full(flat.shape, np.nan)
    out_bh[idx[order]] = BH
    out_holm[idx[order]] = HOM
    return out_bh.reshape(arr.shape), out_holm.reshape(arr.shape)

for trial in range(1000):
    shape = tuple(rng.integers(0,3,size=rng.integers(0,2))) if rng.random()<0.2 else (int(rng.integers(0,10,1)[0]),)
    # mostly arbitrary 2d
    if rng.random()<0.25: shape = tuple(rng.integers(0,4,size=int(rng.integers(1,3))))
    shape = (int(rng.integers(1,8)),)
    p = rng.choice([0.0,0.1,0.2,0.5,0.8,1.0,np.nan,np.inf,-2.0], p=[0.1,0.1,0.1,0.1,0.1,0.1,0.1,0.1,0.1], size=shape).astype(np.float64)
    bh, holm = adjust_pvalues(p)
    bbh, bholm = brute(p)
    # nan equal
    np.testing.assert_allclose(np.nan_to_num(bh, nan=0.0, posinf=1e300), np.nan_to_num(bbh, nan=0.0, posinf=1e300), atol=1e-12)
    np.testing.assert_allclose(np.nan_to_num(holm, nan=0.0, posinf=1e300), np.nan_to_num(bholm, nan=0.0, posinf=1e300), atol=1e-12)
    assert np.isnan(bh[~np.isfinite(p)]).all() and np.isnan(holm[~np.isfinite(p)]).all()

print('random check done')

# tie equality directly
p = np.array([0.3,0.3,0.1,0.3,0.9,np.nan])
bh, holm = adjust_pvalues(p)
print(bh, holm)
assert bh[0]==bh[1]==bh[3] and holm[0]==holm[1]==holm[3]
print('tie equal ok')

Traceback (most recent call last):
  File "/Users/bulat/Documents/inkling-code/repl_worker.py", line 37, in run
    exec(compile(ast.Module(body=head, type_ignores=[]),
  File "<repl>", line 39, in <module>
  File "numpy/random/_generator.pyx", line 899, in numpy.random._generator.Generator.choice
ValueError: Probabilities do not sum to 1. See Notes section of docstring for more information.

[error raised]

[system: 5 of 10 assistant turns left; 200 of 900 s budget used]
--- nudge (warn)
Budget check: ~5 turns remain. Wrap up testing and move toward calling submit with your complete verified solution.
--- round 6 thinking
Need fix test probabilities sum (9 values each p=0.1 =0.9). Use p=9*0.1? sum .9. Fix. We have 5 turns remaining. Need wrap testing. Let's run correct brute with probabilities.
[round 6 thinking]
Need fix test probabilities sum (9 values each p=0.1 =0.9). Use p=9*0.1? sum .9. Fix. We have 5 turns remaining. Need wrap testing. Let's run correct brute with probabilities.
>>> import numpy as np
rng = np.random.default_rng(0)

def brute(p):
    arr = np.asarray(p, dtype=np.float64)
    flat = arr.reshape(-1)
    fin = np.isfinite(flat)
    m = int(fin.sum())
    out_bh = np.full(flat.shape, np.nan); out_holm = np.full(flat.shape, np.nan)
    if m == 0: return out_bh.reshape(arr.shape), out_holm.reshape(arr.shape)
    idx = np.flatnonzero(fin)
    vals = np.clip(flat[fin], 0.0, 1.0)
    order = np.argsort(vals, kind='stable')
    sv = vals[order]
    raw = m * sv / np.arange(1.0, m+1.0)
    BH = np.minimum(np.array([np.min(raw[r-1:]) for r in range(1,m+1)]), 1.0)
    raw_h = (m - np.arange(0.0, m)) * sv
    HOM = np.minimum(np.maximum.accumulate(raw_h), 1.0)
    out_bh[idx[order]] = BH
    out_holm[idx[order]] = HOM
    return out_bh.reshape(arr.shape), out_holm.reshape(arr.shape)

for trial in range(2000):
    if rng.random() < 0.25:
        shape = tuple(rng.integers(1,4, size=int(rng.integers(1,3))))
    else:
        shape = (int(rng.integers(0,8)),)
    p = rng.choice([0.0,0.1,0.2,0.5,0.8,1.0,np.nan,np.inf,-2.0], size=shape).astype(np.float64)
    bh, holm = adjust_pvalues(p)
    bbh, bholm = brute(p)
    np.testing.assert_allclose(np.nan_to_num(bh, nan=-2.0), np.nan_to_num(bbh, nan=-2.0), atol=1e-12, rtol=0)
    np.testing.assert_allclose(np.nan_to_num(holm, nan=-2.0), np.nan_to_num(bholm, nan=-2.0), atol=1e-12, rtol=0)
    np.testing.assert_allclose(np.isnan(bh), np.isnan(bbh))
print('random check done')
p = np.array([0.3,0.3,0.1,0.3,0.9,np.nan])
bh, holm = adjust_pvalues(p)
assert bh[0]==bh[1]==bh[3] and holm[0]==holm[1]==holm[3]
print('tie equal ok', bh, holm)

random check done
tie equal ok [0.375 0.375 0.375 0.375 0.9     nan] [1.  1.  0.5 1.  1.  nan]


[system: 4 of 10 assistant turns left; 215 of 900 s budget used]
--- round 7 thinking
Wait tie equality assertion: p=[0.3,0.3,0.1,0.3,0.9]. Sorting: [0.1,0.3,0.3,0.3,0.9]. BH bh=[0.375,0.375,0.375,0.375,0.9]. Let's verify manually: raw m=5: r1 5*.1=0.5; r2 5*.3/2=.75; r3=.5; r4=.375; r5 .9. cummin right: r4 min(.375,.9)=.375; r3 min(.5,.375,.9)=.375; r2 min(.75,.5,.375,.9)=.375; r1 min(.5,.75,.5,.375,.9)=.375; r5=.9. yes. Ties bh=0.375 equal. Holm: raw r1=.5; r2=4*.3=1.2; r3=3*.3=.9; r4=2*.3=.6; r5=.9. cummax: .5,1.2,1.2? Wait cummax: .5 -> max(.5,1.2)=1.2; max(1.2,.9)=1.2; max(1.2,.6)=1.2; max(1.2,.9)=1.2; cap 1 => all 1 for r2 and r3 and r4? Output shows holm [1,1,0.5,1,1]. Hmm sorted positions correspond original [0.3,0.3,0.1,0.3,0.9]. Sorted Holm values raw: r1 = 5*.1=.5 (orig index2 -> output overall 0.5 at original index 2), r2=1.2->cap1, r3=.9, r4=.6, r5=.9. cummax over prefix: r1 .5; r2 1.2; r3 1.2; r4 1.2; r5 1.2 -> cap [0.5,1,1,1,1]. Assigned to originals: idx2=0.5; idx0,idx1,idx3=1; idx4=1. Output matches. Good. Earlier tie equality assertion bh all equal plus original index2=0.375? Wait output bh [0.375 0.375 0.375 0.375 0.9 nan]. All 0.3 entries incl original index2=0.1 has 0.375? That's wrong? Hold on original index 2 is p=0.1, BH output should be 0.375? Manual sorted r1=.5? Let's map carefully.

Manual: sorted [0.1 (orig2), 0.3 (orig0),0.3(orig1),0.3(orig3),0.9(orig4)]. raw: r1=0.5, r2=.75, r3=.5, r4=.375, r5=.9. cummin right: from right: r5=.9; r4=min(.375,.9)=.375; r3=min(.5,.375,.9)=.375; r2=min(.75,.5,.375,.9)=.375; r1=min(.5,.75,.5,.375,.9)=.375. So r1 gets .375. Yes due to tail. Output index2=0.375. Correct.

Brute-check passed.

Now need submit complete solution code with imports and maybe explanation. We need decide final code. Add imports (numpy as np). Return tuple.

Need be careful np.argsort(vals, kind='stable') stability only ensures stable among equal values; output equal? BH for ties in theory equal. Good. Stable tie doesn't affect guarantees but fine.

Complete solution code should be self-contained. Use double precision float64. Return two float64 arrays same shape. We don't modify inputs. No argparse.

Need maybe include assertion p non-finite output. Fine.

Let's craft final code. We can include a short docstring with complexity and numerical guarantee (not more than three sentences) as allowed? The user asks "Explain any requested complexity or numerical guarantee in at most three sentences." The final response could include three sentences outside code. I can include one short explanation in the final message, and docstring with short comment. Keep docstring concise.

Let's formulate code:

import numpy as np

def adjust_pvalues(p):
    """..."""
    arr = np.asarray(p, dtype=np.float64)
    shape = arr.shape
    flat = arr.reshape(-1)
    finite = np.isfinite(flat)
    bh = np.full(flat.shape, np.nan, dtype=np.float64)
    holm = np.full(flat.shape, np.nan, dtype=np.float64)
    m = int(finite.sum())
    if m == 0:
        return bh.reshape(shape), holm.reshape(shape)
    idx = np.flatnonzero(finite)
    vals = np.clip(flat[finite], 0.0, 1.0)
    order = np.argsort(vals, kind="stable")
    svals = vals[order]
    raw_bh = m * svals / np.arange(1.0, m + 1.0)
    bh = np.minimum(np.minimum.accumulate(raw_bh[::-1])[::-1], 1.0)
    holm_raw = (m - np.arange(0.0, m)) * svals
    holm = np.minimum(np.maximum.accumulate(holm_raw), 1.0)
    out_bh = np.full(flat.shape, np.nan, dtype=np.float64); out_holm = np.full(...)
    out_bh[idx[order]] = bh; out_holm[idx[order]] = holm
    return out_bh.reshape(shape), out_holm.reshape(shape)

But careful: before assigning, I named bh and holm as full arrays; can overwrite local sorted arrays but same variable names in local scope okay, but then use flat output names. Avoid confusion. Write explicit out expressions.

Empty shape handling: bh.reshape(shape) with shape=() works. flat.reshape(-1).

One subtlety: if input is a list of floats, np.asarray converts; shape returned tuple; outputs tuple dtype float64.

The outputs for nonfinite positio
[round 7 thinking]
Wait tie equality assertion: p=[0.3,0.3,0.1,0.3,0.9]. Sorting: [0.1,0.3,0.3,0.3,0.9]. BH bh=[0.375,0.375,0.375,0.375,0.9]. Let's verify manually: raw m=5: r1 5*.1=0.5; r2 5*.3/2=.75; r3=.5; r4=.375; r5 .9. cummin right: r4 min(.375,.9)=.375; r3 min(.5,.375,.9)=.375; r2 min(.75,.5,.375,.9)=.375; r1 min(.5,.75,.5,.375,.9)=.375; r5=.9. yes. Ties bh=0.375 equal. Holm: raw r1=.5; r2=4*.3=1.2; r3=3*.3=.9; r4=2*.3=.6; r5=.9. cummax: .5,1.2,1.2? Wait cummax: .5 -> max(.5,1.2)=1.2; max(1.2,.9)=1.2; max(1.2,.6)=1.2; max(1.2,.9)=1.2; cap 1 => all 1 for r2 and r3 and r4? Output shows holm [1,1,0.5,1,1]. Hmm sorted positions correspond original [0.3,0.3,0.1,0.3,0.9]. Sorted Holm values raw: r1 = 5*.1=.5 (orig index2 -> output overall 0.5 at original index 2), r2=1.2->cap1, r3=.9, r4=.6, r5=.9. cummax over prefix: r1 .5; r2 1.2; r3 1.2; r4 1.2; r5 1.2 -> cap [0.5,1,1,1,1]. Assigned to originals: idx2=0.5; idx0,idx1,idx3=1; idx4=1. Output matches. Good. Earlier tie equality assertion bh all equal plus original index2=0.375? Wait output bh [0.375 0.375 0.375 0.375 0.9 nan]. All 0.3 entries incl original index2=0.1 has 0.375? That's wrong? Hold on original index 2 is p=0.1, BH output should be 0.375? Manual sorted r1=.5? Let's map carefully.

Manual: sorted [0.1 (orig2), 0.3 (orig0),0.3(orig1),0.3(orig3),0.9(orig4)]. raw: r1=0.5, r2=.75, r3=.5, r4=.375, r5=.9. cummin right: from right: r5=.9; r4=min(.375,.9)=.375; r3=min(.5,.375,.9)=.375; r2=min(.75,.5,.375,.9)=.375; r1=min(.5,.75,.5,.375,.9)=.375. So r1 gets .375. Yes due to tail. Output index2=0.375. Correct.

Brute-check passed.

Now need submit complete solution code with imports and maybe explanation. We need decide final code. Add imports (numpy as np). Return tuple.

Need be careful np.argsort(vals, kind='stable') stability only ensures stable among equal values; output equal? BH for ties in theory equal. Good. Stable tie doesn't affect guarantees but fine.

Complete solution code should be self-contained. Use double precision float64. Return two float64 arrays same shape. We don't modify inputs. No argparse.

Need maybe include assertion p non-finite output. Fine.

Let's craft final code. We can include a short docstring with complexity and numerical guarantee (not more than three sentences) as allowed? The user asks "Explain any requested complexity or numerical guarantee in at most three sentences." The final response could include three sentences outside code. I can include one short explanation in the final message, and docstring with short comment. Keep docstring concise.

Let's formulate code:

import numpy as np

def adjust_pvalues(p):
    """..."""
    arr = np.asarray(p, dtype=np.float64)
    shape = arr.shape
    flat = arr.reshape(-1)
    finite = np.isfinite(flat)
    bh = np.full(flat.shape, np.nan, dtype=np.float64)
    holm = np.full(flat.shape, np.nan, dtype=np.float64)
    m = int(finite.sum())
    if m == 0:
        return bh.reshape(shape), holm.reshape(shape)
    idx = np.flatnonzero(finite)
    vals = np.clip(flat[finite], 0.0, 1.0)
    order = np.argsort(vals, kind="stable")
    svals = vals[order]
    raw_bh = m * svals / np.arange(1.0, m + 1.0)
    bh = np.minimum(np.minimum.accumulate(raw_bh[::-1])[::-1], 1.0)
    holm_raw = (m - np.arange(0.0, m)) * svals
    holm = np.minimum(np.maximum.accumulate(holm_raw), 1.0)
    out_bh = np.full(flat.shape, np.nan, dtype=np.float64); out_holm = np.full(...)
    out_bh[idx[order]] = bh; out_holm[idx[order]] = holm
    return out_bh.reshape(shape), out_holm.reshape(shape)

But careful: before assigning, I named bh and holm as full arrays; can overwrite local sorted arrays but same variable names in local scope okay, but then use flat output names. Avoid confusion. Write explicit out expressions.

Empty shape handling: bh.reshape(shape) with shape=() works. flat.reshape(-1).

One subtlety: if input is a list of floats, np.asarray converts; shape returned tuple; outputs tuple dtype float64.

The outputs for nonfinite positio
```
<!-- answer -->
import numpy as np


def adjust_pvalues(p):
    """
    Return Benjamini-Hochberg and Holm adjusted p-values as float64 arrays
    with the same shape as the input.

    Non-finite entries are ignored (NaN in both outputs). Finite entries are
    clipped to [0, 1]. Complexity is O(m log m) for m finite entries plus O(m)
    scans. Finite arithmetic is done in double precision; no input is mutated.
    """
    arr = np.asarray(p, dtype=np.float64)
    shape = arr.shape
    flat = arr.reshape(-1)
    finite = np.isfinite(flat)
    out_bh = np.full(flat.shape, np.nan, dtype=np.float64)
    out_holm = np.full(flat.shape, np.nan, dtype=np.float64)
    m = int(finite.sum())
    if m == 0:
        return out_bh.reshape(shape), out_holm.reshape(shape)

    idx = np.flatnonzero(finite)
    vals = np.clip(flat[finite], 0.0, 1.0)
    order = np.argsort(vals, kind="stable")
    svals = vals[order]

    raw_bh = m * svals / np.arange(1.0, m + 1.0, dtype=np.float64)
    bh_sorted = np.minimum(np.minimum.accumulate(raw_bh[::-1])[::-1], 1.0)

    raw_holm = (m - np.arange(0.0, m, dtype=np.float64)) * svals
    holm_sorted = np.minimum(np.maximum.accumulate(raw_holm), 1.0)

    out_bh[idx[order]] = bh_sorted
    out_holm[idx[order]] = holm_sorted
    return out_bh.reshape(shape), out_holm.reshape(shape)