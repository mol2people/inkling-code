import numpy as np


def reml_subspace_nll(z, Q, dates, v1, phi1, v2, phi2, v0):
    z = np.asarray(z, dtype=np.float64).ravel()
    Q = np.asarray(Q, dtype=np.float64)
    dates = np.asarray(dates, dtype=np.float64).ravel()
    if Q.ndim != 2 or Q.shape[0] != dates.size:
        return np.inf
    n, r = Q.shape
    if z.size != r or n == 0:
        return np.inf
    if not (np.all(np.isfinite(z)) and np.all(np.isfinite(Q)) and np.all(np.isfinite(dates))):
        return np.inf
    S = np.zeros((r, r), dtype=np.float64)
    for v, phi in ((float(v1), float(phi1)), (float(v2), float(phi2))):
        if v == 0.0:
            continue
        if not np.isfinite(v):
            return np.inf
        if phi == 0.0:
            U = np.zeros((n, r), dtype=np.float64)
            i = 0
            while i < n:
                j = i
                while j < n and dates[j] == dates[i]:
                    j += 1
                group_sum = Q[i:j].sum(axis=0)
                U[i:j] = group_sum
                i = j
            S += v * (Q.T @ U)
            continue
        if phi < 0.0 or np.isnan(phi):
            return np.inf
        t = np.log(phi)
        T = np.zeros((n, r), dtype=np.float64)
        T[0] = Q[0]
        for i in range(1, n):
            T[i] = np.exp(t * (dates[i] - dates[i - 1])) * T[i - 1] + Q[i]
        G = np.zeros((n, r), dtype=np.float64)
        G[n - 1] = Q[n - 1]
        for i in range(n - 2, -1, -1):
            G[i] = Q[i] + np.exp(t * (dates[i + 1] - dates[i])) * G[i + 1]
        U = T + G - Q
        S += v * (Q.T @ U)
    if v0 != 0.0:
        if not np.isfinite(v0):
            return np.inf
        S += v0 * np.eye(r, dtype=np.float64)
    L = np.zeros((r, r), dtype=np.float64)
    logdet = 0.0
    for i in range(r):
        for j in range(i + 1):
            s = S[i, j] - np.dot(L[i, :j], L[j, :j])
            if i == j:
                if not np.isfinite(s) or s <= 0.0:
                    return np.inf
                L[i, i] = np.sqrt(s)
                logdet += np.log(L[i, i])
            else:
                L[i, j] = s / L[j, j]
    x = np.zeros(r, dtype=np.float64)
    for i in range(r):
        s = z[i] - np.dot(L[i, :i], x[:i])
        if L[i, i] <= 0.0 or not np.isfinite(s):
            return np.inf
        x[i] = s / L[i, i]
    if not np.all(np.isfinite(x)):
        return np.inf
    val = logdet + 0.5 * np.dot(x, x)
    if not np.isfinite(val):
        return np.inf
    return float(val)
