<!-- profile=gemma4-26b-a4b-ck qid=19 ts=2026-12-16T00:00:00Z -->
<!-- answer -->
import numpy as np

def bands(point, a, b):
    m = len(point)
    finite_cols_mask = np.isfinite(point)
    if not np.any(finite_cols_mask):
        return np.full(m, np.nan), np.full(m, np.nan)
    finite_col_indices = np.where(finite_cols_mask)[0]
    diff = a - b
    row_mask = np.all(np.isfinite(diff[:, finite_col_indices]), axis=1)
    surviving_diff = diff[row_mask]
    surviving_a = a[row_mask]
    if len(surviving_diff) < 2:
        return np.full(m, np.nan), np.full(m, np.nan)
    col_sd = np.std(surviving_diff[:, finite_col_indices], axis=0, ddof=1)
    devs = np.abs(surviving_a[:, finite_col_indices] - point[finite_col_indices]) / col_sd
    row_max_dev = np.max(devs, axis=1)
    multiplier = np.percentile(row_max_dev, 95, method='linear')
    res_low = np.full(m, np.nan)
    res_high = np.full(m, np.nan)
    res_low[finite_col_indices] = point[finite_col_indices] - multiplier * col_sd
    res_high[finite_col_indices] = point[finite_col_indices] + multiplier * col_sd
    return res_low, res_high
