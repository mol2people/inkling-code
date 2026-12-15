import numpy as np


def spectrum(t, Q, L, f, Y):
    t = np.asarray(t, dtype=float)
    Q = np.asarray(Q, dtype=float)
    L = np.asarray(L, dtype=float)
    f = np.asarray(f, dtype=float)
    Y = np.asarray(Y, dtype=float)

    n = t.shape[0]
    r = Q.shape[1]
    B = Y.shape[0]
    tau = t - t[0]
    QT = Q.T

    # Residual coordinates, whitened by solving with the lower Cholesky factor
    W = np.linalg.solve(L, QT @ Y.T)  # (r, B)
    energy = (W * W).sum(axis=0)

    out = np.zeros((B, f.size), dtype=float)
    for j, freq in enumerate(f):
        angle = 2.0 * np.pi * freq * tau
        base = np.column_stack((np.cos(angle), np.sin(angle)))  # (n, 2) raw
        A = np.linalg.solve(L, QT @ base)                      # (r, 2) transformed
        U, S, _ = np.linalg.svd(A, full_matrices=False)
        if S.size == 0 or S[0] <= 0.0:
            continue  # rank-zero harmonic pair: empty projection
        keep = S > 1e-10 * S[0]
        Uk = U[:, keep]
        proj = Uk.T @ W                              # (k, B)
        explained = (proj * proj).sum(axis=0)
        nonzero = energy > 0.0
        res = np.zeros(B)
        res[nonzero] = explained[nonzero] / energy[nonzero]
        out[:, j] = res
    return out
