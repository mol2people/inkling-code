import numpy as np


def paired_diff(point_a, point_b, A, B):
    pa = np.asarray(point_a)
    pb = np.asarray(point_b)
    arrA = np.asarray(A)
    arrB = np.asarray(B)

    if pa.ndim != 1 or pb.ndim != 1:
        raise ValueError("point vectors must be 1-D")
    if pa.shape != pb.shape:
        raise ValueError("point vectors must be equal-length")
    if arrA.ndim != 2 or arrB.ndim != 2:
        raise ValueError("bootstrap matrices must be 2-D")
    if arrA.shape != arrB.shape:
        raise ValueError("bootstrap matrices must have identical shape")
    if arrA.shape[1] != pa.shape[0]:
        raise ValueError("bootstrap matrices must match the point vector length")

    keep_cols = np.isfinite(pa) & np.isfinite(pb)
    keep_rows = np.any(np.isfinite(arrA), axis=1) & np.any(np.isfinite(arrB), axis=1)
    diff = pa[keep_cols] - pb[keep_cols]

    if not np.any(keep_cols):
        return diff, np.full(diff.shape, np.nan), np.full(diff.shape, np.nan), 0

    D = arrA[keep_rows][:, keep_cols] - arrB[keep_rows][:, keep_cols]
    lo = np.full(diff.shape, np.nan)
    hi = np.full(diff.shape, np.nan)

    for j in range(D.shape[1]):
        vals = D[:, j]
        vals = vals[vals == vals]
        if vals.size == 0:
            continue
        vals = np.sort(vals)
        n = vals.size
        for idx, q in enumerate((0.025, 0.975)):
            pos = q * (n - 1)
            i = int(np.floor(pos))
            j2 = i + 1
            frac = pos - i
            y = (vals[i] * (1.0 - frac) + vals[j2] * frac) if j2 < n else vals[i]
            if idx == 0:
                lo[j] = y
            else:
                hi[j] = y

    nb = int(np.count_nonzero(keep_rows))
    return diff, lo, hi, nb
