<!-- profile=gemma4-26b-a4b-ck qid=11 ts=2026-12-16T00:52:08+0100 -->
<!-- answer -->
import numpy as np


def _quad_kernel(Q, dates, phi):
    n, r = Q.shape
    if n == 0:
        return np.zeros((r, r), dtype=np.float64)
    if n == 1:
        return np.outer(Q[0], Q[0])
    diff = np.diff(dates)
    factor = np.power(float(phi), diff)
    left = np.empty((n, r), dtype=np.float64)
    cur = Q[0].copy()
    left[0] = cur
    for i in range(1, n):
        cur = factor[i - 1] * cur + Q[i]
        left[i] = cur
    right = np.empty((n, r), dtype=np.float64)
    cur = Q[n - 1].copy()
    right[n - 1] = cur
    for i in range(n - 2, -1, -1):
        cur = factor[i] * cur + Q[i]
        right[i] = cur
    left += right
    left -= Q
    return Q.T @ left


def reml_subspace_nll(z, Q, dates, v1, phi1, v2, phi2, v0):
    # Time O(n*r + n*r^2 + r^3), memory O(n*r + r^2), linear in n.
    # Exponential-kernel products use stable O(n) recursions; error is O(n*eps) relative to dense arithmetic.
    z_arr = np.asarray(z, dtype=np.float64).ravel()
    Q_arr = np.asarray(Q, dtype=np.float64)
    if Q_arr.ndim == 1:
        Q_arr = Q_arr.reshape(-1, 1)
    dates_arr = np.asarray(dates, dtype=np.float64).ravel()
    if Q_arr.ndim != 2 or Q_arr.shape[0] != dates_arr.shape[0] or Q_arr.shape[1] != z_arr.shape[0]:
        return float("inf")
    n, r = Q_arr.shape
    try:
        M1 = _quad_kernel(Q_arr, dates_arr, phi1)
        M2 = _quad_kernel(Q_arr, dates_arr, phi2)
        S = float(v1) * M1 + float(v2) * M2 + float(v0) * np.eye(r, dtype=np.float64)
    except Exception:
        return float("inf")
    S = 0.5 * (S + S.T)
    if not np.all(np.isfinite(S)):
        return float("inf")
    try:
        L = np.linalg.cholesky(S)
    except np.linalg.LinAlgError:
        return float("inf")
    if not np.all(np.isfinite(L)) or np.any(np.diag(L) <= 0.0):
        return float("inf")
    try:
        y = np.linalg.solve(L, z_arr)
    except np.linalg.LinAlgError:
        return float("inf")
    if not np.all(np.isfinite(y)):
        return float("inf")
    val = float(np.sum(np.log(np.diag(L))) + 0.5 * np.dot(y, y))
    if not np.isfinite(val):
        return float("inf")
    return val
