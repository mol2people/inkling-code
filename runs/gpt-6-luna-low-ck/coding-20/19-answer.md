<!-- profile=gpt-6-luna-low-ck qid=19 ts=2026-12-15T13:32:11+01:00 -->
<!-- answer -->
import numpy as np

def bands(point, a, b):
    point = np.asarray(point, dtype=np.float64)
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)
    m = point.size
    lower = np.full(m, np.nan, dtype=np.float64)
    upper = np.full(m, np.nan, dtype=np.float64)
    columns = np.isfinite(point)
    if not np.any(columns):
        return lower, upper
    differences = a[:, columns] - b[:, columns]
    rows = np.all(np.isfinite(differences), axis=1)
    differences = differences[rows]
    if differences.shape[0] < 2:
        return lower, upper
    selected_point = point[columns]
    sd = np.std(differences, axis=0, ddof=1)
    maxima = np.max(np.abs((differences - selected_point) / sd), axis=1)
    multiplier = np.quantile(maxima, 0.95, method='linear')
    lower[columns] = selected_point - multiplier * sd
    upper[columns] = selected_point + multiplier * sd
    return lower, upper
