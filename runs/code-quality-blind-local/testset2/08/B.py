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
