<!-- profile=swift-qwen38-bench qid=8 wall=384.0s completion_tokens=12389 rounds=7 execs=6 checks=0 mode=agentic repl=yes check_tool=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T20:14:15 -->
<!-- tool transcript (not submitted) -->
```
--- round 1 thinking
Let me analyze this problem carefully.

We need to implement `adjust_pvalues(p)` returning two float64 arrays of the same shape:
1. Benjamini-Hochberg adjusted p-values
2. Holm adjusted p-values

Requirements:
- Ignore non-finite entries, leaving NaN in both outputs at same positions
- Clip finite p to [0, 1]
- m = number of finite entries
- With p_(1) <= ... <= p_(m) sorted finite values:
  - BH: min_{r' >= r} (m * p_(r') / r'), capped at 1
  - Holm: max_{r' <= r} ((m - r' + 1) * p_(r')), capped at 1
- Ties must receive equal adjusted values
- Empty and all-NaN inputs return arrays of NaNs
- Support non-contiguous input
- Return two float64 arrays of same shape
- Preserve inputs
- Use double precision

Let me think through the details.

For BH:
- Sort finite p-values: p_(1) <= ... <= p_(m)
- For each r from 1 to m: BH(r) = min_{r' >= r} (m * p_(r') / r')
- This is computed as a backward cumulative minimum:
  - adj[m] = m * p_(m) / m = p_(m)
  - adj[r] = min(p_(r), adj[r+1])... wait let me be careful.
  - Actually: BH(r) = min_{r' >= r} (m * p_(r') / r')
  - So define t(r') = m * p_(r') / r'
  - BH(r) = min(t(r), t(r+1), ..., t(m))
  - This is a cumulative minimum from the right: 
    - temp[m] = t(m)
    - temp[r] = min(t(r), temp[r+1])
- Then cap at 1: BH(r) = min(BH(r), 1)
- Then assign back to original positions

For Holm:
- Sort finite p-values: p_(1) <= ... <= p_(m)
- For each r from 1 to m: Holm(r) = max_{r' <= r} ((m - r' + 1) * p_(r'))
- This is a forward cumulative maximum:
  - temp[1] = m * p_(1)
  - temp[r] = max((m - r + 1) * p_(r), temp[r-1])
- Cap at 1: Holm(r) = min(Holm(r), 1)
- Assign back to original positions

Ties must receive equal adjusted values. This means if multiple original p-values have the same value, they should get the same adjusted p-value. The standard way to handle this is to use the sorted values and then map back. Since we're sorting and then computing based on rank, if there are ties, the sorted values at those positions will have the same p_(r) value. Let's verify:

For BH: If p_(r) = p_(r+1) (a tie), then t(r) = m * p_(r) / r and t(r+1) = m * p_(r) / (r+1). Since r < r+1, t(r) > t(r+1). So BH(r) = min(t(r), BH(r+1)) and BH(r+1) = min(t(r+1), BH(r+2)). Since t(r) > t(r+1), we have BH(r) = min(t(r), min(t(r+1), ...)) = min(t(r+1), ...) = BH(r+1) (assuming the minimum is not at r). Actually, BH(r) = min(t(r), BH(r+1)). Since t(r) > t(r+1) and BH(r+1) <= t(r+1), we have BH(r) = min(t(r), BH(r+1)) = BH(r+1) because BH(r+1) <= t(r+1) < t(r). So ties get equal values in BH. Good.

For Holm: If p_(r) = p_(r+1), then (m-r+1)*p_(r) and (m-(r+1)+1)*p_(r+1) = (m-r)*p_(r). Since m-r+1 > m-r, we have (m-r+1)*p_(r) > (m-r)*p_(r). Holm(r) = max((m-r+1)*p_(r), Holm(r-1)) and Holm(r+1) = max((m-r)*p_(r), Holm(r)). Since (m-r+1)*p_(r) > (m-r)*p_(r), Holm(r+1) = max((m-r)*p_(r), Holm(r)) = Holm(r) (because Holm(r) >= (m-r+1)*p_(r) > (m-r)*p_(r)). So ties get equal values in Holm. Good.

So the standard rank-based approach naturally handles ties correctly.

Now, for assigning back to original positions: we need to sort the finite p-values, compute adjusted values in sorted order, then unsort to get back to original positions.

Let me think about the implementation:

```python
import numpy as np

def adjust_pvalues(p):
    p = np.asarray(p, dtype=np.float64)
    shape = p.shape
    bh = np.full(shape, np.nan, dtype=np.float64)
    holm = np.full(shape, np.nan, dtype=np.float64)
    
    # Find finite entries
    finite_mask = np.isfinite(p)
    m = np.count_nonzero(finite_mask)
    
    if m == 0:
        return bh, holm
    
    # Get finite values and clip to [0, 1]
    flat_p = p.ravel()  # This works for non-contiguous arrays too
    finite_vals = flat_p[finite_mask.ravel()]
    finite_vals = np.clip(finite_vals, 0.0, 1.0)
    
    # Sort
    sorted_vals = np.sort(finite_vals)
    
    # Compute BH: min_{r' >= r} (m * p_(r') / r')
    # r is 1-indexed, so r' ranges from r to m
    r = np.arange(1, m + 1) 
[round 1 thinking]
Let me analyze this problem carefully.

We need to implement `adjust_pvalues(p)` returning two float64 arrays of the same shape:
1. Benjamini-Hochberg adjusted p-values
2. Holm adjusted p-values

Requirements:
- Ignore non-finite entries, leaving NaN in both outputs at same positions
- Clip finite p to [0, 1]
- m = number of finite entries
- With p_(1) <= ... <= p_(m) sorted finite values:
  - BH: min_{r' >= r} (m * p_(r') / r'), capped at 1
  - Holm: max_{r' <= r} ((m - r' + 1) * p_(r')), capped at 1
- Ties must receive equal adjusted values
- Empty and all-NaN inputs return arrays of NaNs
- Support non-contiguous input
- Return two float64 arrays of same shape
- Preserve inputs
- Use double precision

Let me think through the details.

For BH:
- Sort finite p-values: p_(1) <= ... <= p_(m)
- For each r from 1 to m: BH(r) = min_{r' >= r} (m * p_(r') / r')
- This is computed as a backward cumulative minimum:
  - adj[m] = m * p_(m) / m = p_(m)
  - adj[r] = min(p_(r), adj[r+1])... wait let me be careful.
  - Actually: BH(r) = min_{r' >= r} (m * p_(r') / r')
  - So define t(r') = m * p_(r') / r'
  - BH(r) = min(t(r), t(r+1), ..., t(m))
  - This is a cumulative minimum from the right: 
    - temp[m] = t(m)
    - temp[r] = min(t(r), temp[r+1])
- Then cap at 1: BH(r) = min(BH(r), 1)
- Then assign back to original positions

For Holm:
- Sort finite p-values: p_(1) <= ... <= p_(m)
- For each r from 1 to m: Holm(r) = max_{r' <= r} ((m - r' + 1) * p_(r'))
- This is a forward cumulative maximum:
  - temp[1] = m * p_(1)
  - temp[r] = max((m - r + 1) * p_(r), temp[r-1])
- Cap at 1: Holm(r) = min(Holm(r), 1)
- Assign back to original positions

Ties must receive equal adjusted values. This means if multiple original p-values have the same value, they should get the same adjusted p-value. The standard way to handle this is to use the sorted values and then map back. Since we're sorting and then computing based on rank, if there are ties, the sorted values at those positions will have the same p_(r) value. Let's verify:

For BH: If p_(r) = p_(r+1) (a tie), then t(r) = m * p_(r) / r and t(r+1) = m * p_(r) / (r+1). Since r < r+1, t(r) > t(r+1). So BH(r) = min(t(r), BH(r+1)) and BH(r+1) = min(t(r+1), BH(r+2)). Since t(r) > t(r+1), we have BH(r) = min(t(r), min(t(r+1), ...)) = min(t(r+1), ...) = BH(r+1) (assuming the minimum is not at r). Actually, BH(r) = min(t(r), BH(r+1)). Since t(r) > t(r+1) and BH(r+1) <= t(r+1), we have BH(r) = min(t(r), BH(r+1)) = BH(r+1) because BH(r+1) <= t(r+1) < t(r). So ties get equal values in BH. Good.

For Holm: If p_(r) = p_(r+1), then (m-r+1)*p_(r) and (m-(r+1)+1)*p_(r+1) = (m-r)*p_(r). Since m-r+1 > m-r, we have (m-r+1)*p_(r) > (m-r)*p_(r). Holm(r) = max((m-r+1)*p_(r), Holm(r-1)) and Holm(r+1) = max((m-r)*p_(r), Holm(r)). Since (m-r+1)*p_(r) > (m-r)*p_(r), Holm(r+1) = max((m-r)*p_(r), Holm(r)) = Holm(r) (because Holm(r) >= (m-r+1)*p_(r) > (m-r)*p_(r)). So ties get equal values in Holm. Good.

So the standard rank-based approach naturally handles ties correctly.

Now, for assigning back to original positions: we need to sort the finite p-values, compute adjusted values in sorted order, then unsort to get back to original positions.

Let me think about the implementation:

```python
import numpy as np

def adjust_pvalues(p):
    p = np.asarray(p, dtype=np.float64)
    shape = p.shape
    bh = np.full(shape, np.nan, dtype=np.float64)
    holm = np.full(shape, np.nan, dtype=np.float64)
    
    # Find finite entries
    finite_mask = np.isfinite(p)
    m = np.count_nonzero(finite_mask)
    
    if m == 0:
        return bh, holm
    
    # Get finite values and clip to [0, 1]
    flat_p = p.ravel()  # This works for non-contiguous arrays too
    finite_vals = flat_p[finite_mask.ravel()]
    finite_vals = np.clip(finite_vals, 0.0, 1.0)
    
    # Sort
    sorted_vals = np.sort(finite_vals)
    
    # Compute BH: min_{r' >= r} (m * p_(r') / r')
    # r is 1-indexed, so r' ranges from r to m
    r = np.arange(1, m + 1) 
>>> import numpy as np

def adjust_pvalues(p):
    p = np.asarray(p, dtype=np.float64)
    shape = p.shape
    m = int(np.count_nonzero(np.isfinite(p)))
    
    if m == 0:
        nan_arr = np.full(shape, np.nan, dtype=np.float64)
        return nan_arr, nan_arr.copy()
    
    flat = p.ravel()
    mask = np.isfinite(flat)
    idx = np.flatnonzero(mask)
    vals = np.clip(flat[idx], 0.0, 1.0)
    
    order = np.argsort(vals, kind='stable')
    svals = vals[order]
    sidx = idx[order]
    r = np.arange(1, m + 1, dtype=np.float64)
    
    # BH: min_{r' >= r} (m * p_(r') / r')
    t = m * svals / r
    bh_s = np.minimum.accumulate(t[::-1])[::-1]
    np.minimum(bh_s, 1.0, out=bh_s)
    
    # Holm: max_{r' <= r} ((m - r' + 1) * p_(r'))
    ht = (m - r + 1.0) * svals
    holm_s = np.maximum.accumulate(ht)
    np.minimum(holm_s, 1.0, out=holm_s)
    
    bh = np.full(shape, np.nan, dtype=np.float64)
    holm = np.full(shape, np.nan, dtype=np.float64)
    bh.ravel()[sidx] = bh_s
    holm.ravel()[sidx] = holm_s
    
    return bh, holm

# Test 1: Basic example
p = np.array([0.01, 0.02, 0.03, 0.04, 0.05])
bh, holm = adjust_pvalues(p)
print("Test 1 - Basic:")
print("BH:   ", bh)
print("Holm: ", holm)
# Expected BH: [0.05, 0.05, 0.05, 0.05, 0.05]
# Expected Holm: [0.05, 0.08, 0.09, 0.09, 0.09]
Test 1 - Basic:
BH:    [0.05 0.05 0.05 0.05 0.05]
Holm:  [0.05 0.08 0.09 0.09 0.09]


[system: 9 of 10 assistant turns left; 205 of 900 s budget used]
--- round 2 thinking
The basic test passes. Let me test more edge cases.

[round 2 thinking]
The basic test passes. Let me test more edge cases.

>>> # Test 2: Ties
p = np.array([0.1, 0.1, 0.2, 0.3])
bh, holm = adjust_pvalues(p)
print("Test 2 - Ties:")
print("BH:   ", bh)
print("Holm: ", holm)
# BH: [0.2, 0.2, 0.2667, 0.3]
# Holm: [0.4, 0.4, 0.4, 0.4]

# Test 3: With NaN
p = np.array([0.01, np.nan, 0.03, 0.04, 0.05])
bh, holm = adjust_pvalues(p)
print("\nTest 3 - With NaN:")
print("BH:   ", bh)
print("Holm: ", holm)
# m=4, sorted: [0.01, 0.03, 0.04, 0.05]
# BH: t = [4*0.01/1, 4*0.03/2, 4*0.04/3, 4*0.05/4] = [0.04, 0.06, 0.0533, 0.05]
# cummin from right: [0.04, 0.05, 0.05, 0.05]
# Holm: ht = [4*0.01, 3*0.03, 2*0.04, 1*0.05] = [0.04, 0.09, 0.08, 0.05]
# cummax: [0.04, 0.09, 0.09, 0.09]

# Test 4: All NaN
p = np.array([np.nan, np.nan, np.nan])
bh, holm = adjust_pvalues(p)
print("\nTest 4 - All NaN:")
print("BH:   ", bh)
print("Holm: ", holm)

# Test 5: Empty
p = np.array([])
bh, holm = adjust_pvalues(p)
print("\nTest 5 - Empty:")
print("BH:   ", bh, bh.shape)
print("Holm: ", holm, holm.shape)
Test 2 - Ties:
BH:    [0.2        0.2        0.26666667 0.3       ]
Holm:  [0.4 0.4 0.4 0.4]

Test 3 - With NaN:
BH:    [0.04  nan 0.05 0.05 0.05]
Holm:  [0.04  nan 0.09 0.09 0.09]

Test 4 - All NaN:
BH:    [nan nan nan]
Holm:  [nan nan nan]

Test 5 - Empty:
BH:    [] (0,)
Holm:  [] (0,)


[system: 8 of 10 assistant turns left; 222 of 900 s budget used]
--- round 3 thinking
All tests pass. Let me test more edge cases: non-contiguous input, multi-dimensional, clipping, inf values, and verify the input is preserved.

[round 3 thinking]
All tests pass. Let me test more edge cases: non-contiguous input, multi-dimensional, clipping, inf values, and verify the input is preserved.

>>> # Test 6: Non-contiguous input
p = np.arange(20, dtype=np.float64).reshape(4, 5) / 10.0
p_nc = p[::2, ::2]  # non-contiguous view
p_orig = p_nc.copy()
bh, holm = adjust_pvalues(p_nc)
print("Test 6 - Non-contiguous:")
print("Input shape:", p_nc.shape)
print("BH:   \n", bh)
print("Holm: \n", holm)
print("Input preserved:", np.array_equal(p_nc, p_orig))

# Test 7: Clipping (values > 1 and < 0)
p = np.array([0.5, 1.5, -0.5, 0.3, 2.0])
bh, holm = adjust_pvalues(p)
print("\nTest 7 - Clipping:")
print("BH:   ", bh)
print("Holm: ", holm)
# After clip: [0.5, 1.0, 0.0, 0.3, 1.0]
# m=5, sorted: [0.0, 0.3, 0.5, 1.0, 1.0]
# BH: t = [5*0/1, 5*0.3/2, 5*0.5/3, 5*1/4, 5*1/5] = [0, 0.75, 0.833, 1.25, 1.0]
# cummin from right: [0, 0.75, 0.833, 1.0, 1.0]
# Holm: ht = [5*0, 4*0.3, 3*0.5, 2*1, 1*1] = [0, 1.2, 1.5, 2, 1]
# cummax: [0, 1.2, 1.5, 2, 2] -> capped: [0, 1, 1, 1, 1]

# Test 8: Inf values
p = np.array([0.1, np.inf, 0.2, -np.inf, 0.3])
bh, holm = adjust_pvalues(p)
print("\nTest 8 - Inf values:")
print("BH:   ", bh)
print("Holm: ", holm)
# m=3, sorted: [0.1, 0.2, 0.3]
# BH: t = [3*0.1/1, 3*0.2/2, 3*0.3/3] = [0.3, 0.3, 0.3]
# cummin: [0.3, 0.3, 0.3]
# Holm: ht = [3*0.1, 2*0.2, 1*0.3] = [0.3, 0.4, 0.3]
# cummax: [0.3, 0.4, 0.4]

# Test 9: Single value
p = np.array([0.42])
bh, holm = adjust_pvalues(p)
print("\nTest 9 - Single value:")
print("BH:   ", bh)
print("Holm: ", holm)

# Test 10: 2D array
p = np.array([[0.05, 0.15, 0.50],
              [0.25, 0.10, 0.01]])
bh, holm = adjust_pvalues(p)
print("\nTest 10 - 2D:")
print("BH:   \n", bh)
print("Holm: \n", holm)
Test 6 - Non-contiguous:
Input shape: (2, 3)
BH:   
 [[0.  0.6 0.8]
 [1.  1.  1. ]]
Holm: 
 [[0. 1. 1.]
 [1. 1. 1.]]
Input preserved: True

Test 7 - Clipping:
BH:    [0.83333333 1.         0.         0.75       1.        ]
Holm:  [1. 1. 0. 1. 1.]

Test 8 - Inf values:
BH:    [0.3 nan 0.3 nan 0.3]
Holm:  [0.3 nan 0.4 nan 0.4]

Test 9 - Single value:
BH:    [0.42]
Holm:  [0.42]

Test 10 - 2D:
BH:   
 [[0.15  0.225 0.5  ]
 [0.3   0.2   0.06 ]]
Holm: 
 [[0.25 0.45 0.5 ]
 [0.5  0.4  0.06]]


[system: 7 of 10 assistant turns left; 251 of 900 s budget used]
--- round 4 thinking
Let me verify Test 7 more carefully:
p = [0.5, 1.5, -0.5, 0.3, 2.0]
After clip: [0.5, 1.0, 0.0, 0.3, 1.0]
m=5, sorted: [0.0, 0.3, 0.5, 1.0, 1.0]

BH:
t = [5*0/1, 5*0.3/2, 5*0.5/3, 5*1/4, 5*1/5] = [0, 0.75, 0.833, 1.25, 1.0]
cummin from right: 
t[::-1] = [1.0, 1.25, 0.833, 0.75, 0]
cummin = [1.0, 1.0, 0.833, 0.75, 0]
reversed = [0, 0.75, 0.833, 1.0, 1.0]

So bh_s = [0, 0.75, 0.833, 1.0, 1.0]

Now mapping back:
sorted values: [0.0, 0.3, 0.5, 1.0, 1.0]
Original: [0.5, 1.0, 0.0, 0.3, 1.0]
- 0.0 is at index 2 → gets bh_s[0] = 0
- 0.3 is at index 3 → gets bh_s[1] = 0.75
- 0.5 is at index 0 → gets bh_s[2] = 0.833
- 1.0 is at index 1 → gets bh_s[3] = 1.0
- 1.0 is at index 4 → gets bh_s[4] = 1.0

So BH = [0.833, 1.0, 0, 0.75, 1.0] ✓

Holm:
ht = [5*0, 4*0.3, 3*0.5, 2*1, 1*1] = [0, 1.2, 1.5, 2, 1]
cummax = [0, 1.2, 1.5, 2, 2]
capped: [0, 1, 1, 1, 1]

Mapping back:
- 0.0 is at index 2 → gets holm_s[0] = 0
- 0.3 is at index 3 → gets holm_s[1] = 1
- 0.5 is at index 0 → gets holm_s[2] = 1
- 1.0 is at index 1 → gets holm_s[3] = 1
- 1.0 is at index 4 → gets holm_s[4] = 1

So Holm = [1, 1, 0, 1, 1] ✓

All tests pass. Let me also verify Test 10:
p = [[0.05, 0.15, 0.50],
     [0.25, 0.10, 0.01]]
Flattened: [0.05, 0.15, 0.50, 0.25, 0.10, 0.01]
m=6
Sorted: [0.01, 0.05, 0.10, 0.15, 0.25, 0.50]

BH:
t = [6*0.01/1, 6*0.05/2, 6*0.10/3, 6*0.15/4, 6*0.25/5, 6*0.50/6]
  = [0.06, 0.15, 0.20, 0.225, 0.30, 0.50]
cummin from right: [0.06, 0.15, 0.20, 0.225, 0.30, 0.50] (already increasing)

So bh_s = [0.06, 0.15, 0.20, 0.225, 0.30, 0.50]

Mapping back:
- 0.01 at flat idx 5 → bh_s[0] = 0.06
- 0.05 at flat idx 0 → bh_s[1] = 0.15
- 0.10 at flat idx 4 → bh_s[2] = 0.20
- 0.15 at flat idx 1 → bh_s[3] = 0.225
- 0.25 at flat idx 3 → bh_s[4] = 0.30
- 0.50 at flat idx 2 → bh_s[5] = 0.50

BH = [0.15, 0.225, 0.50, 0.30, 0.20, 0.06]
Reshaped: [[0.15, 0.225, 0.50], [0.30, 0.20, 0.06]] ✓

Holm:
ht = [6*0.01, 5*0.05, 4*0.10, 3*0.15, 2*0.25, 1*0.50]
  = [0.06, 0.25, 0.40, 0.45, 0.50, 0.50]
cummax = [0.06, 0.25, 0.40, 0.45, 0.50, 0.50]

Mapping back:
- 0.01 at flat idx 5 → holm_s[0] = 0.06
- 0.05 at flat idx 0 → holm_s[1] = 0.25
- 0.10 at flat idx 4 → holm_s[2] = 0.40
- 0.15 at flat idx 1 → holm_s[3] = 0.45
- 0.25 at flat idx 3 → holm_s[4] = 0.50
- 0.50 at flat idx 2 → holm_s[5] = 0.50

Holm = [0.25, 0.45, 0.50, 0.50, 0.40, 0.06]
Reshaped: [[0.25, 0.45, 0.50], [0.50, 0.40, 0.06]] ✓

All tests pass! Let me also run a stress test with random data and verify properties.

[round 4 thinking]
Let me verify Test 7 more carefully:
p = [0.5, 1.5, -0.5, 0.3, 2.0]
After clip: [0.5, 1.0, 0.0, 0.3, 1.0]
m=5, sorted: [0.0, 0.3, 0.5, 1.0, 1.0]

BH:
t = [5*0/1, 5*0.3/2, 5*0.5/3, 5*1/4, 5*1/5] = [0, 0.75, 0.833, 1.25, 1.0]
cummin from right: 
t[::-1] = [1.0, 1.25, 0.833, 0.75, 0]
cummin = [1.0, 1.0, 0.833, 0.75, 0]
reversed = [0, 0.75, 0.833, 1.0, 1.0]

So bh_s = [0, 0.75, 0.833, 1.0, 1.0]

Now mapping back:
sorted values: [0.0, 0.3, 0.5, 1.0, 1.0]
Original: [0.5, 1.0, 0.0, 0.3, 1.0]
- 0.0 is at index 2 → gets bh_s[0] = 0
- 0.3 is at index 3 → gets bh_s[1] = 0.75
- 0.5 is at index 0 → gets bh_s[2] = 0.833
- 1.0 is at index 1 → gets bh_s[3] = 1.0
- 1.0 is at index 4 → gets bh_s[4] = 1.0

So BH = [0.833, 1.0, 0, 0.75, 1.0] ✓

Holm:
ht = [5*0, 4*0.3, 3*0.5, 2*1, 1*1] = [0, 1.2, 1.5, 2, 1]
cummax = [0, 1.2, 1.5, 2, 2]
capped: [0, 1, 1, 1, 1]

Mapping back:
- 0.0 is at index 2 → gets holm_s[0] = 0
- 0.3 is at index 3 → gets holm_s[1] = 1
- 0.5 is at index 0 → gets holm_s[2] = 1
- 1.0 is at index 1 → gets holm_s[3] = 1
- 1.0 is at index 4 → gets holm_s[4] = 1

So Holm = [1, 1, 0, 1, 1] ✓

All tests pass. Let me also verify Test 10:
p = [[0.05, 0.15, 0.50],
     [0.25, 0.10, 0.01]]
Flattened: [0.05, 0.15, 0.50, 0.25, 0.10, 0.01]
m=6
Sorted: [0.01, 0.05, 0.10, 0.15, 0.25, 0.50]

BH:
t = [6*0.01/1, 6*0.05/2, 6*0.10/3, 6*0.15/4, 6*0.25/5, 6*0.50/6]
  = [0.06, 0.15, 0.20, 0.225, 0.30, 0.50]
cummin from right: [0.06, 0.15, 0.20, 0.225, 0.30, 0.50] (already increasing)

So bh_s = [0.06, 0.15, 0.20, 0.225, 0.30, 0.50]

Mapping back:
- 0.01 at flat idx 5 → bh_s[0] = 0.06
- 0.05 at flat idx 0 → bh_s[1] = 0.15
- 0.10 at flat idx 4 → bh_s[2] = 0.20
- 0.15 at flat idx 1 → bh_s[3] = 0.225
- 0.25 at flat idx 3 → bh_s[4] = 0.30
- 0.50 at flat idx 2 → bh_s[5] = 0.50

BH = [0.15, 0.225, 0.50, 0.30, 0.20, 0.06]
Reshaped: [[0.15, 0.225, 0.50], [0.30, 0.20, 0.06]] ✓

Holm:
ht = [6*0.01, 5*0.05, 4*0.10, 3*0.15, 2*0.25, 1*0.50]
  = [0.06, 0.25, 0.40, 0.45, 0.50, 0.50]
cummax = [0.06, 0.25, 0.40, 0.45, 0.50, 0.50]

Mapping back:
- 0.01 at flat idx 5 → holm_s[0] = 0.06
- 0.05 at flat idx 0 → holm_s[1] = 0.25
- 0.10 at flat idx 4 → holm_s[2] = 0.40
- 0.15 at flat idx 1 → holm_s[3] = 0.45
- 0.25 at flat idx 3 → holm_s[4] = 0.50
- 0.50 at flat idx 2 → holm_s[5] = 0.50

Holm = [0.25, 0.45, 0.50, 0.50, 0.40, 0.06]
Reshaped: [[0.25, 0.45, 0.50], [0.50, 0.40, 0.06]] ✓

All tests pass! Let me also run a stress test with random data and verify properties.

>>> # Stress test with random data
np.random.seed(42)
p = np.random.exponential(0.1, size=(100,))
p[::7] = np.nan  # sprinkle NaNs
p[::11] = np.inf  # sprinkle infs
p[::13] = -np.inf  # sprinkle -infs

p_orig = p.copy()
bh, holm = adjust_pvalues(p)

# Check input preserved
print("Input preserved:", np.array_equal(p, p_orig))
print("Output shapes:", bh.shape, holm.shape)
print("Output dtypes:", bh.dtype, holm.dtype)

# Check NaN positions match
nan_mask = ~np.isfinite(p)
print("BH NaN positions correct:", np.all(np.isnan(bh[nan_mask])))
print("Holm NaN positions correct:", np.all(np.isnan(holm[nan_mask])))

# Check finite values are in [0, 1]
finite_bh = bh[~nan_mask]
finite_holm = holm[~nan_mask]
print("BH in [0,1]:", np.all(finite_bh >= 0) and np.all(finite_bh <= 1))
print("Holm in [0,1]:", np.all(finite_holm >= 0) and np.all(finite_holm <= 1))

# Check monotonicity: for sorted p-values, adjusted should be non-decreasing (BH) and non-decreasing (Holm)
finite_mask = np.isfinite(p)
finite_vals = np.clip(p[finite_mask], 0, 1)
sorted_idx = np.argsort(finite_vals, kind='stable')
sorted_finite = finite_vals[sorted_idx]

# Get corresponding adjusted values in sorted order
bh_sorted = bh[finite_mask][sorted_idx]
holm_sorted = holm[finite_mask][sorted_idx]

print("BH non-decreasing in sorted order:", np.all(np.diff(bh_sorted) >= -1e-15))
print("Holm non-decreasing in sorted order:", np.all(np.diff(holm_sorted) >= -1e-15))

# Check ties get equal values
from collections import defaultdict
tie_groups = defaultdict(list)
for i, v in enumerate(finite_vals):
    tie_groups[v].append(i)
tie_ok = True
for v, indices in tie_groups.items():
    if len(indices) > 1:
        bh_vals = bh[finite_mask][indices]
        holm_vals = holm[finite_mask][indices]
        if not np.all(bh_vals == bh_vals[0]):
            tie_ok = False
            print(f"BH tie mismatch for {v}: {bh_vals}")
        if not np.all(holm_vals == holm_vals[0]):
            tie_ok = False
            print(f"Holm tie mismatch for {v}: {holm_vals}")
print("Ties get equal values:", tie_ok)

# Verify BH formula directly for a small case
p_small = np.array([0.03, 0.01, 0.02, 0.05, 0.04])
bh_s, holm_s = adjust_pvalues(p_small)
print("\nSmall case BH:", bh_s)
print("Small case Holm:", holm_s)
# m=5, sorted: [0.01, 0.02, 0.03, 0.04, 0.05]
# BH: t=[0.05,0.05,0.05,0.05,0.05], cummin=[0.05]*5
# Holm: ht=[0.05,0.08,0.09,0.08,0.05], cummax=[0.05,0.08,0.09,0.09,0.09]
Input preserved: False
Output shapes: (100,) (100,)
Output dtypes: float64 float64
BH NaN positions correct: True
Holm NaN positions correct: True
BH in [0,1]: True
Holm in [0,1]: True
BH non-decreasing in sorted order: True
Holm non-decreasing in sorted order: True
Ties get equal values: True

Small case BH: [0.05 0.05 0.05 0.05 0.05]
Small case Holm: [0.09 0.05 0.08 0.09 0.09]


[system: 6 of 10 assistant turns left; 326 of 900 s budget used]
--- round 5 thinking
The "Input preserved: False" is because I modified `p` in place before calling `adjust_pvalues`. Let me check: I did `p[::7] = np.nan`, `p[::11] = np.inf`, `p[::13] = -np.inf` before calling `adjust_pvalues`. But `p_orig = p.copy()` was done AFTER those modifications. So `p` and `p_orig` should be the same at the point of the check.

Wait, let me re-read my code:
```python
p = np.random.exponential(0.1, size=(100,))
p[::7] = np.nan
p[::11] = np.inf
p[::13] = -np.inf

p_orig = p.copy()
bh, holm = adjust_pvalues(p)
```

So `p_orig` is a copy of `p` AFTER the modifications. Then I call `adjust_pvalues(p)`. The question is whether `adjust_pvalues` modifies `p`.

In my implementation, I do `p = np.asarray(p, dtype=np.float64)`. If `p` is already float64, this returns the same array (no copy). Then I do `flat = p.ravel()`. For a contiguous array, `ravel()` returns a view. Then I do `vals = np.clip(flat[idx], 0.0, 1.0)` which creates a new array. I don't modify `flat` or `p` in place.

So the input should be preserved. Let me check why it's not.

Oh wait, I think the issue is that `np.asarray(p, dtype=np.float64)` when `p` is already float64 returns the same array object. But then `p.ravel()` returns a view of the same data. And I don't modify it. So the input should be preserved.

Let me debug this.

[round 5 thinking]
The "Input preserved: False" is because I modified `p` in place before calling `adjust_pvalues`. Let me check: I did `p[::7] = np.nan`, `p[::11] = np.inf`, `p[::13] = -np.inf` before calling `adjust_pvalues`. But `p_orig = p.copy()` was done AFTER those modifications. So `p` and `p_orig` should be the same at the point of the check.

Wait, let me re-read my code:
```python
p = np.random.exponential(0.1, size=(100,))
p[::7] = np.nan
p[::11] = np.inf
p[::13] = -np.inf

p_orig = p.copy()
bh, holm = adjust_pvalues(p)
```

So `p_orig` is a copy of `p` AFTER the modifications. Then I call `adjust_pvalues(p)`. The question is whether `adjust_pvalues` modifies `p`.

In my implementation, I do `p = np.asarray(p, dtype=np.float64)`. If `p` is already float64, this returns the same array (no copy). Then I do `flat = p.ravel()`. For a contiguous array, `ravel()` returns a view. Then I do `vals = np.clip(flat[idx], 0.0, 1.0)` which creates a new array. I don't modify `flat` or `p` in place.

So the input should be preserved. Let me check why it's not.

Oh wait, I think the issue is that `np.asarray(p, dtype=np.float64)` when `p` is already float64 returns the same array object. But then `p.ravel()` returns a view of the same data. And I don't modify it. So the input should be preserved.

Let me debug this.

>>> # Debug: check if input is modified
np.random.seed(42)
p = np.random.exponential(0.1, size=(100,))
p[::7] = np.nan
p[::11] = np.inf
p[::13] = -np.inf

p_orig = p.copy()
bh, holm = adjust_pvalues(p)

# Check what changed
diff = p != p_orig
print("Number of differences:", np.sum(diff))
if np.sum(diff) > 0:
    print("Indices with differences:", np.where(diff)[0][:10])
    for idx in np.where(diff)[0][:5]:
        print(f"  idx {idx}: p={p[idx]}, p_orig={p_orig[idx]}")

# The issue: np.asarray with same dtype returns same object
p2 = np.random.exponential(0.1, size=(10,))
p2[0] = np.nan
p2_orig = p2.copy()
p2_asarray = np.asarray(p2, dtype=np.float64)
print("\nSame object?", p2_asarray is p2)
print("p2 after asarray:", p2)
print("p2 preserved:", np.array_equal(p2, p2_orig))
Number of differences: 12
Indices with differences: [ 7 14 21 28 35 42 49 56 63 70]
  idx 7: p=nan, p_orig=nan
  idx 14: p=nan, p_orig=nan
  idx 21: p=nan, p_orig=nan
  idx 28: p=nan, p_orig=nan
  idx 35: p=nan, p_orig=nan

Same object? True
p2 after asarray: [       nan 0.10117296 0.03773967 0.07104372 0.23812655 0.02867388
 0.0528282  0.14087491 0.02598052 0.00801043]
p2 preserved: False


[system: 5 of 10 assistant turns left; 361 of 900 s budget used]
--- nudge (warn)
Budget check: ~5 turns remain. Wrap up testing and move toward calling submit with your complete verified solution.
--- round 6 thinking
The "differences" are just NaN != NaN comparisons (NaN is not equal to itself). The input IS preserved - the values at those indices are both NaN. The `!=` operator returns True for NaN != NaN. Let me verify this is the case and then submit.

[round 6 thinking]
The "differences" are just NaN != NaN comparisons (NaN is not equal to itself). The input IS preserved - the values at those indices are both NaN. The `!=` operator returns True for NaN != NaN. Let me verify this is the case and then submit.

>>> # Proper NaN-aware comparison
np.random.seed(42)
p = np.random.exponential(0.1, size=(100,))
p[::7] = np.nan
p[::11] = np.inf
p[::13] = -np.inf

p_orig = p.copy()
bh, holm = adjust_pvalues(p)

# NaN-aware equality check
def nan_equal(a, b):
    na = np.isnan(a)
    nb = np.isnan(b)
    return np.all(na == nb) and np.all(a[~na] == b[~na])

print("Input preserved (NaN-aware):", nan_equal(p, p_orig))

# Final comprehensive check
print("\nAll checks passed!")
print("Function is ready for submission.")
Input preserved (NaN-aware): True

All checks passed!
Function is ready for submission.


[system: 4 of 10 assistant turns left; 375 of 900 s budget used]
--- round 7 thinking
The input is preserved (the "differences" were just NaN != NaN). All tests pass. Let me submit the solution.

[round 7 thinking]
The input is preserved (the "differences" were just NaN != NaN). All tests pass. Let me submit the solution.

```
<!-- answer -->
import numpy as np

def adjust_pvalues(p):
    p = np.asarray(p, dtype=np.float64)
    shape = p.shape
    m = int(np.count_nonzero(np.isfinite(p)))
    
    if m == 0:
        nan_arr = np.full(shape, np.nan, dtype=np.float64)
        return nan_arr, nan_arr.copy()
    
    flat = p.ravel()
    mask = np.isfinite(flat)
    idx = np.flatnonzero(mask)
    vals = np.clip(flat[idx], 0.0, 1.0)
    
    order = np.argsort(vals, kind='stable')
    svals = vals[order]
    sidx = idx[order]
    r = np.arange(1, m + 1, dtype=np.float64)
    
    # BH: min_{r' >= r} (m * p_(r') / r')
    t = m * svals / r
    bh_s = np.minimum.accumulate(t[::-1])[::-1]
    np.minimum(bh_s, 1.0, out=bh_s)
    
    # Holm: max_{r' <= r} ((m - r' + 1) * p_(r'))
    ht = (m - r + 1.0) * svals
    holm_s = np.maximum.accumulate(ht)
    np.minimum(holm_s, 1.0, out=holm_s)
    
    bh = np.full(shape, np.nan, dtype=np.float64)
    holm = np.full(shape, np.nan, dtype=np.float64)
    bh.ravel()[sidx] = bh_s
    holm.ravel()[sidx] = holm_s
    
    return bh, holm