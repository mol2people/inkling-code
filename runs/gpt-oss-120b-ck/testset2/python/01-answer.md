<!-- profile=gpt-oss-120b-ck qid=1 ts=2026-12-16T15:06:00 -->
<!-- answer -->
import numpy as np

def boot_indices(labels, strata, B, seed):
    """Stratified bootstrap indices.
    labels and strata are 1‑D arrays of equal length.
    Returns an (B, n) int64 array of resampled positions.
    """
    labels = np.asarray(labels)
    strata = np.asarray(strata)
    n = labels.shape[0]
    if n == 0:
        return np.empty((B, 0), dtype=np.int64)
    rng = np.random.default_rng(np.uint64(seed))
    # group positions by (label, stratum) preserving order
    dtype = [('label', labels.dtype), ('stratum', strata.dtype)]
    structured = np.empty(n, dtype=dtype)
    structured['label'] = labels
    structured['stratum'] = strata
    # argsort by label then stratum then original index
    order = np.lexsort((np.arange(n), strata, labels))
    positions = np.arange(n)[order]
    # iterate over groups in sorted order
    out = np.empty((B, n), dtype=np.int64)
    out[:] = -1
    i = 0
    while i < n:
        start = i
        cur_label = labels[order[i]]
        cur_stratum = strata[order[i]]
        while i < n and labels[order[i]] == cur_label and strata[order[i]] == cur_stratum:
            i += 1
        group = positions[start:i]
        cell_size = group.size
        draws = rng.choice(group, size=(B, cell_size), replace=True)
        out[:, group] = draws
    return out
