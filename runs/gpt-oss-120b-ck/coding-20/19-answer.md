<!-- profile=gpt-oss-120b-ck qid=19 ts=2026-12-16T15:05:00 -->
<!-- answer -->
import numpy as np

def bands(point, a, b):
    """Compute simultaneous bootstrap confidence bands.
    point : (m,) contrast vector
    a, b : (B, m) bootstrap matrices (aligned)
    Returns two (m,) arrays: lower and upper bounds, NaN where excluded.
    """
    point = np.asarray(point, dtype=np.float64)
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)
    # keep columns where point finite
    col_mask = np.isfinite(point)
    if not np.any(col_mask):
        return np.full_like(point, np.nan), np.full_like(point, np.nan)
    # keep rows where a-b finite for every retained column
    diff = a - b
    row_mask = np.all(np.isfinite(diff[:, col_mask]), axis=1)
    if row_mask.sum() < 2 or col_mask.sum() == 0:
        lower = np.full_like(point, np.nan)
        upper = np.full_like(point, np.nan)
        return lower, upper
    # compute column standard deviations of surviving differences (ddof=1)
    diffs_kept = diff[row_mask][:, col_mask]
    sd = np.std(diffs_kept, axis=0, ddof=1)
    # compute multiplier
    point_kept = point[col_mask]
    rel = np.abs(diffs_kept - point_kept) / sd
    row_max = np.max(rel, axis=1)
    multiplier = np.percentile(row_max, 95, method='linear')
    lower = np.full_like(point, np.nan)
    upper = np.full_like(point, np.nan)
    lower[col_mask] = point[col_mask] - multiplier * sd
    upper[col_mask] = point[col_mask] + multiplier * sd
    return lower, upper
