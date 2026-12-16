<!-- profile=llama33-70b-ck qid=6 ts=2026-12-16T00:34:22+01:00 -->
<!-- answer -->
import numpy as np


def band_counts(age, sex, edges):
    age_arr = np.asarray(age, dtype=np.float64)
    sex_arr = np.asarray(sex, dtype=np.float64)
    edges_arr = np.asarray(edges, dtype=np.float64)

    p = edges_arr.size - 1
    counts = np.zeros((p, 2), dtype=np.int64)

    if p > 0:
        finite = np.isfinite(age_arr) & np.isfinite(sex_arr)
        valid_sex = (sex_arr == 0.0) | (sex_arr == 1.0)
        in_range = (age_arr >= edges_arr[0]) & (age_arr < edges_arr[-1])
        keep = finite & valid_sex & in_range

        if np.any(keep):
            a = age_arr[keep]
            s = sex_arr[keep]
            band = np.searchsorted(edges_arr, a, side="right") - 1

            female = band[s == 1.0]
            male = band[s == 0.0]
            counts[:, 0] = np.bincount(female, minlength=p).astype(np.int64)
            counts[:, 1] = np.bincount(male, minlength=p).astype(np.int64)

    both_positive = (counts[:, 0] > 0) & (counts[:, 1] > 0)
    return counts, both_positive
