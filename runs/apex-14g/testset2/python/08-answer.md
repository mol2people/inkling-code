<!-- profile=inkling-pi qid=8 wall=368.4s completion_tokens=19033 rounds=10 execs=9 mode=agentic repl=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T06:08:03 -->
<!-- tool transcript (not submitted) -->
```
>>> import numpy as np, itertools, random

def bh_raw(ps):
    ps=np.asarray(ps,dtype=float)
    m=len(ps)
    adj=np.full(m,np.nan)
    terms=np.array([m*ps[i]/(i+1) for i in range(m)])
    for r in range(m):
        adj[r]=min(terms[r:])
    return np.minimum(adj,1.0)

def holm_raw(ps):
    ps=np.asarray(ps,dtype=float)
    m=len(ps)
    adj=np.full(m,np.nan)
    terms=np.array([(m-(i))*ps[i] for i in range(m)]) # (m-r'+1)*p_r' = (m - i)*ps[i]
    for r in range(m):
        adj[r]=max(terms[:r+1])
    return np.minimum(adj,1.0)
n=0
bad_bh=0; bad_holm=0
for _ in range(10000):
    m=random.randint(1,6)
    # random values in {0, .1, .2, .3} clipped
    p=np.array([random.choice([0.0,0.05,0.1,0.2,0.3,0.4,0.5,0.7,0.9,1.0]) for _ in range(m)])
    p.sort()
    ab=bh_raw(p); ah=holm_raw(p)
    for i in range(m):
        for j in range(i+1,m):
            if p[i]==p[j]:
                if ab[i]!=ab[j]: bad_bh+=1; print('bh tie diff',p,i,j,ab)
                if ah[i]!=ah[j]: bad_holm+=1; print('holm tie diff',p,i,j,ah)
                break
print('done bad',bad_bh,bad_holm)

done bad 0 0

>>> bad_bh=0; bad_holm=0
# enumerate m up to 6, values 0..3 sorted nondecreasing
vals=[0.0,0.1,0.2,0.3,0.7,1.0]
count=0
for m in range(1,7):
    for comb in itertools.combinations_with_replacement(vals,m):
        p=np.array(comb,dtype=float)
        ab=bh_raw(p); ah=holm_raw(p)
        for i in range(m):
            for j in range(i+1,m):
                if p[i]==p[j]:
                    count+=1
                    if ab[i]!=ab[j]:
                        bad_bh+=1; print('bad bh',p,i,j,ab)
                    if ah[i]!=ah[j]:
                        bad_holm+=1; print('bad holm',p,i,j,ah)
print('count',count,'bad',bad_bh,bad_holm)

count 2970 bad 0 0

>>> from pathlib import Path
code = '''
import numpy as np

def adjust_pvalues(p):
    arr = np.asarray(p, dtype=np.float64)
    shape = arr.shape
    finite = np.isfinite(arr)
    out_bh = np.full(shape, np.nan, dtype=np.float64)
    out_holm = np.full(shape, np.nan, dtype=np.float64)
    m = int(finite.sum(dtype=np.int64))
    if m == 0:
        return out_bh, out_holm

    flat_finite = finite.reshape(-1)
    flat_arr = arr.reshape(-1)
    flat_idx = np.nonzero(flat_finite)[0]
    values = np.clip(flat_arr[flat_idx], 0.0, 1.0)
    order = np.argsort(values, kind="stable")
    sorted_values = values[order]

    ranks = np.arange(1, m + 1, dtype=np.float64)
    # Benjamini-Hochberg: suffix minimum of m*p_(r)/r
    bh_terms = m * sorted_values / ranks
    adj_bh = np.minimum.accumulate(bh_terms[::-1])[::-1]
    # Holm: prefix maximum of (m - r + 1)*p_(r)
    holm_terms = (m - ranks + 1.0) * sorted_values
    adj_holm = np.maximum.accumulate(holm_terms)
    adj_bh = np.minimum(adj_bh, 1.0)
    adj_holm = np.minimum(adj_holm, 1.0)

    # make exactly equal within ties (clipped), retaining the formula's value
    uniq, inverse, counts = np.unique(sorted_values, return_inverse=True, return_counts=True)
    starts = np.cumsum(counts) - counts
    ends = np.cumsum(counts) - 1
    adj_bh_group = adj_bh[ends]
    adj_holm_group = adj_holm[starts]
    adj_bh_sorted = np.repeat(adj_bh_group, counts)
    adj_holm_sorted = np.repeat(adj_holm_group, counts)

    np.take(out_bh.reshape(-1), flat_idx[order], out=np.take(out_bh.reshape(-1), flat_idx[order]))  # placeholder no
    return out_bh, out_holm
'''
print(code.count('\n'))

41

>>> code = '''
import numpy as np

def adjust_pvalues(p):
    arr = np.asarray(p, dtype=np.float64)
    shape = arr.shape
    finite = np.isfinite(arr)
    m = int(finite.sum(dtype=np.int64))
    flat_size = arr.size
    out_bh_flat = np.full(flat_size, np.nan, dtype=np.float64)
    out_holm_flat = np.full(flat_size, np.nan, dtype=np.float64)
    if m == 0:
        return out_bh_flat.reshape(shape), out_holm_flat.reshape(shape)

    flat_finite = finite.reshape(-1)
    flat_arr = arr.reshape(-1)
    flat_idx = np.nonzero(flat_finite)[0]
    values = np.clip(flat_arr[flat_idx], 0.0, 1.0)
    order = np.argsort(values, kind="stable")
    sorted_values = values[order]

    ranks = np.arange(1.0, m + 1.0, dtype=np.float64)
    # Benjamini-Hochberg: suffix minimum of m*p_(r)/r
    bh_terms = m * sorted_values / ranks
    adj_bh = np.minimum.accumulate(bh_terms[::-1])[::-1]
    # Holm: prefix maximum of (m - r + 1)*p_(r)
    holm_terms = (m - ranks + 1.0) * sorted_values
    adj_holm = np.maximum.accumulate(holm_terms)
    adj_bh = np.minimum(adj_bh, 1.0)
    adj_holm = np.minimum(adj_holm, 1.0)

    # equalize within ties exactly, retaining the formula's value
    counts = np.array([np.sum(sorted_values == sv) for sv in np.unique(sorted_values)], dtype=np.int64)
    starts = np.cumsum(counts) - counts
    ends = np.cumsum(counts) - 1
    adj_bh_sorted = np.repeat(adj_bh[ends], counts)
    adj_holm_sorted = np.repeat(adj_holm[starts], counts)

    out_bh_flat[flat_idx[order]] = adj_bh_sorted
    out_holm_flat[flat_idx[order]] = adj_holm_sorted
    return out_bh_flat.reshape(shape), out_holm_flat.reshape(shape)
'''
print(code.count('\n'))

41

>>> code = '''
import numpy as np

def adjust_pvalues(p):
    arr = np.asarray(p, dtype=np.float64)
    shape = arr.shape
    finite = np.isfinite(arr)
    m = int(finite.sum(dtype=np.int64))
    flat_size = arr.size
    out_bh_flat = np.full(flat_size, np.nan, dtype=np.float64)
    out_holm_flat = np.full(flat_size, np.nan, dtype=np.float64)
    if m == 0:
        return out_bh_flat.reshape(shape), out_holm_flat.reshape(shape)

    flat_finite = finite.reshape(-1)
    flat_arr = arr.reshape(-1)
    flat_idx = np.nonzero(flat_finite)[0]
    values = np.clip(flat_arr[flat_idx], 0.0, 1.0)
    order = np.argsort(values, kind="stable")
    sorted_values = values[order]

    ranks = np.arange(1.0, m + 1.0, dtype=np.float64)
    # Benjamini-Hochberg: suffix minimum of m*p_(r)/r
    bh_terms = m * sorted_values / ranks
    adj_bh = np.minimum.accumulate(bh_terms[::-1])[::-1]
    # Holm: prefix maximum of (m - r + 1)*p_(r)
    holm_terms = (m - ranks + 1.0) * sorted_values
    adj_holm = np.maximum.accumulate(holm_terms)
    adj_bh = np.minimum(adj_bh, 1.0)
    adj_holm = np.minimum(adj_holm, 1.0)

    # equalize within ties exactly, retaining the formula's value
    _, counts = np.unique(sorted_values, return_counts=True)
    starts = np.cumsum(counts) - counts
    ends = np.cumsum(counts) - 1
    adj_bh_sorted = np.repeat(adj_bh[ends], counts)
    adj_holm_sorted = np.repeat(adj_holm[starts], counts)

    out_bh_flat[flat_idx[order]] = adj_bh_sorted
    out_holm_flat[flat_idx[order]] = adj_holm_sorted
    return out_bh_flat.reshape(shape), out_holm_flat.reshape(shape)
'''
ns={}
exec(code, ns)
p=np.array([0.10,0.05,0.01,np.nan,0.5])
b,h=ns['adjust_pvalues'](p)
print(b)
print(h)

[0.13333333 0.1        0.04              nan 0.5       ]
[0.2  0.15 0.04  nan 0.5 ]

>>> def reference_adjust_pvalues(p):
    arr = np.asarray(p, dtype=np.float64)
    finite = np.isfinite(arr)
    flat = arr.reshape(-1)
    fidx = np.nonzero(finite.reshape(-1))[0]
    m=len(fidx)
    shape=arr.shape
    out_bh=np.full(arr.size,np.nan).reshape(shape)
    out_holm=np.full(arr.size,np.nan).reshape(shape)
    if m==0: return out_bh,out_holm
    values=np.clip(flat[fidx],0.0,1.0)
    order=np.argsort(values,kind='stable')
    svals=values[order]
    ranks=np.arange(1,m+1)
    bh=np.zeros(m); holm=np.zeros(m)
    for r in range(m):
        bh[r]=min(m*svals[r:]/(ranks[r:])) # wrong: ranks[r:] array broadcasting? min of numpy array?
        # fix
        pass
    # proper
    bh=np.full(m,np.nan); holm=np.full(m,np.nan)
    terms_bh=m*svals/ranks
    terms_holm=(m-ranks+1)*svals
    lf=terms_bh.astype(float)
    for r in range(m):
        bh[r]=min(terms_bh[r:])
    for r in range(m):
        holm[r]=max(terms_holm[:r+1])
    bh=np.minimum(bh,1.0); holm=np.minimum(holm,1.0)
    # exact tie enforcement by group (not necessary)
    uniq, inv = np.unique(svals, return_inverse=True)
    counts=np.array([np.sum(inv==i) for i in range(len(uniq))])
    starts=np.cumsum(counts)-counts
    ends=np.cumsum(counts)-1
    bh2=np.repeat(bh[ends],counts); holm2=np.repeat(holm[starts],counts)
    flat_out_bh=np.full(arr.size,np.nan); flat_out_holm=np.full(arr.size,np.nan)
    flat_out_bh[fidx[order]]=bh2; flat_out_holm[fidx[order]]=holm2
    return flat_out_bh.reshape(shape), flat_out_holm.reshape(shape)

ns={}; exec(code, ns); adjust=ns['adjust_pvalues']
random.seed(0)
for trial in range(1000):
    n=random.randint(0,8)
    shape=(random.randint(1,4), random.randint(1,4)) if random.random()<0.5 else (random.randint(1,5),)
    n_total=int(np.prod(shape))
    p=np.random.rand(n_total) if n_total else np.array([])
    p=p.reshape(shape)
    # set some nan/inf, negatives, >1
    r=np.random.random(p.shape)
    p=p.astype(np.float64)
    p[r<0.2]=np.nan
    p[r>=0.2]=p[r>=0.2]+np.random.normal(size=(r>=0.2).sum())*0.5
    if p.size:
        # clip test with NaN etc
        p[r<0.05]=10.0
        p[r<0.08]=-3.0
    # noncontiguous view
    big=np.zeros((p.shape[0]+3,p.shape[1]+3) if p.ndim==2 else (p.shape[0]+3,), dtype=np.float64)
    if p.ndim==2: big[1:1+p.shape[0],1:1+p.shape[1]] = p
    else: big[2:2+p.shape[0]] = p
    view = big[1:1+p.shape[0],1:1+p.shape[1]] if p.ndim==2 else big[2:2+p.shape[0]]
    a,b=adjust(view)
    ra,rb=reference_adjust_pvalues(view)
    assert a.shape==view.shape and b.shape==view.shape
    np.testing.assert_allclose(a,ra,rtol=0,atol=1e-15,equal_nan=True)
    np.testing.assert_allclose(b,rb,rtol=0,atol=1e-15,equal_nan=True)
print('tests ok')

tests ok

>>> ns={}; exec(code, ns); adjust=ns['adjust_pvalues']
print(adjust(np.array([np.nan,np.inf,np.nan])))
print(adjust(np.array([]))[0].shape, adjust(np.array([]))[1].shape)
print(adjust(np.array([0.0,1.0])))
print(adjust(np.array([0.0,0.0,1.0])))
# exact ties after clipping
print(adjust(np.array([-1.0,0.5,2.0,0.0])))
# scalar
print(adjust(0.5))
# empty 2d
print(adjust(np.zeros((0,3)))[0].shape)
# non-contiguous with tie values after clip including inf ignored
big=np.zeros((4,4))
big[1:3,0:2] = np.array([[0.0,0.5],[1.0,np.nan]])
view=big[1:3,0:2]
print(adjust(view))
print(adjust(np.array([0.5])))

(array([nan, nan, nan]), array([nan, nan, nan]))
(0,) (0,)
(array([0., 1.]), array([0., 1.]))
(array([0., 0., 1.]), array([0., 0., 1.]))
(array([0.        , 0.66666667, 1.        , 0.        ]), array([0., 1., 1., 0.]))
(array(0.5), array(0.5))
(0, 3)
(array([[0.  , 0.75],
       [1.  ,  nan]]), array([[ 0.,  1.],
       [ 1., nan]]))
(array([0.5]), array([0.5]))

>>> ns={}; exec(code, ns); adjust=ns['adjust_pvalues']
print(adjust(np.array([0.0,0.0,0.5,0.5])))
print(adjust(np.array([0.0,0.5,0.0,0.5])))
print(adjust(np.array([0.3,0.3,0.3])))

(array([0. , 0. , 0.5, 0.5]), array([0., 0., 1., 1.]))
(array([0. , 0.5, 0. , 0.5]), array([0., 1., 0., 1.]))
(array([0.3, 0.3, 0.3]), array([0.9, 0.9, 0.9]))

>>> final_code = '''
import numpy as np

# Complexity is O(m log m) due to one O(m log m) sort, plus O(m) suffix-min/prefix-max work; extra space is O(m).
# Finite entries are clipped to [0,1] before sorting, with non-finite positions left as NaN.
# Within exact ties, the same adjusted value is shared by using the tie-group representative for both methods.

def adjust_pvalues(p):
    arr = np.asarray(p, dtype=np.float64)
    shape = arr.shape
    finite = np.isfinite(arr)
    m = int(finite.sum(dtype=np.int64))
    flat_size = arr.size
    out_bh_flat = np.full(flat_size, np.nan, dtype=np.float64)
    out_holm_flat = np.full(flat_size, np.nan, dtype=np.float64)
    if m == 0:
        return out_bh_flat.reshape(shape), out_holm_flat.reshape(shape)

    flat_finite = finite.reshape(-1)
    flat_arr = arr.reshape(-1)
    flat_idx = np.nonzero(flat_finite)[0]
    values = np.clip(flat_arr[flat_idx], 0.0, 1.0)
    order = np.argsort(values, kind="stable")
    sorted_values = values[order]

    ranks = np.arange(1.0, m + 1.0, dtype=np.float64)
    bh_terms = m * sorted_values / ranks
    adj_bh = np.minimum.accumulate(bh_terms[::-1])[::-1]

    holm_terms = (m - ranks + 1.0) * sorted_values
    adj_holm = np.maximum.accumulate(holm_terms)

    adj_bh = np.minimum(adj_bh, 1.0)
    adj_holm = np.minimum(adj_holm, 1.0)

    # Keep exact ties exactly equal by using one representative per tie group.
    _, counts = np.unique(sorted_values, return_counts=True)
    start = np.cumsum(counts) - counts
    end = np.cumsum(counts) - 1
    adj_bh_sorted = np.repeat(adj_bh[end], counts)
    adj_holm_sorted = np.repeat(adj_holm[start], counts)

    out_bh_flat[flat_idx[order]] = adj_bh_sorted
    out_holm_flat[flat_idx[order]] = adj_holm_sorted
    return out_bh_flat.reshape(shape), out_holm_flat.reshape(shape)
'''
exec(final_code)
print(adjust_pvalues(np.array([0.10,0.05,0.01,np.nan,0.5])))
print(adjust_pvalues(np.array([0.0,0.0,0.5,0.5])))
print(adjust_pvalues(np.array([]))[0].shape)

(array([0.13333333, 0.1       , 0.04      ,        nan, 0.5       ]), array([0.2 , 0.15, 0.04,  nan, 0.5 ]))
(array([0. , 0. , 0.5, 0.5]), array([0., 0., 1., 1.]))
(0,)

```
<!-- answer -->
import numpy as np

# Complexity is O(m log m) due to one O(m log m) sort, plus O(m) suffix-min/prefix-max work; extra space is O(m).
# Finite entries are clipped to [0,1] before sorting, with non-finite positions left as NaN.
# Within exact ties, the same adjusted value is shared by using the tie-group representative for both methods.

def adjust_pvalues(p):
    arr = np.asarray(p, dtype=np.float64)
    shape = arr.shape
    finite = np.isfinite(arr)
    m = int(finite.sum(dtype=np.int64))
    flat_size = arr.size
    out_bh_flat = np.full(flat_size, np.nan, dtype=np.float64)
    out_holm_flat = np.full(flat_size, np.nan, dtype=np.float64)
    if m == 0:
        return out_bh_flat.reshape(shape), out_holm_flat.reshape(shape)

    flat_finite = finite.reshape(-1)
    flat_arr = arr.reshape(-1)
    flat_idx = np.nonzero(flat_finite)[0]
    values = np.clip(flat_arr[flat_idx], 0.0, 1.0)
    order = np.argsort(values, kind="stable")
    sorted_values = values[order]

    ranks = np.arange(1.0, m + 1.0, dtype=np.float64)
    bh_terms = m * sorted_values / ranks
    adj_bh = np.minimum.accumulate(bh_terms[::-1])[::-1]

    holm_terms = (m - ranks + 1.0) * sorted_values
    adj_holm = np.maximum.accumulate(holm_terms)

    adj_bh = np.minimum(adj_bh, 1.0)
    adj_holm = np.minimum(adj_holm, 1.0)

    # Keep exact ties exactly equal by using one representative per tie group.
    _, counts = np.unique(sorted_values, return_counts=True)
    start = np.cumsum(counts) - counts
    end = np.cumsum(counts) - 1
    adj_bh_sorted = np.repeat(adj_bh[end], counts)
    adj_holm_sorted = np.repeat(adj_holm[start], counts)

    out_bh_flat[flat_idx[order]] = adj_bh_sorted
    out_holm_flat[flat_idx[order]] = adj_holm_sorted
    return out_bh_flat.reshape(shape), out_holm_flat.reshape(shape)
