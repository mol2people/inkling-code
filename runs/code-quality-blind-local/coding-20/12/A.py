import numpy as np

def spectrum(t, Q, L, f, Y):
    t = np.asarray(t, dtype=float)
    Q = np.asarray(Q, dtype=float)
    L = np.asarray(L, dtype=float)
    f = np.asarray(f, dtype=float).reshape(-1)
    Y = np.asarray(Y, dtype=float)

    B = Y.shape[0]
    tau = t - t[0]

    # Residual coordinates = Q.T @ column; whiten by solving with L.
    Z = np.linalg.solve(L, Q.T @ Y.T)

    total = np.sum(Z * Z, axis=0)

    out = np.zeros((B, f.size), dtype=float)
    for j, freq in enumerate(f):
        w = 2.0 * np.pi * freq * tau
        xc = np.linalg.solve(L, Q.T @ np.cos(w))
        xs = np.linalg.solve(L, Q.T @ np.sin(w))
        X = np.column_stack([xc, xs])  # r x 2 harmonic pair design

        U, sv, _ = np.linalg.svd(X, full_matrices=False)
        if sv.size == 0:
            continue
        keep = sv > 1e-10 * sv[0]
        if not np.any(keep):
            continue
        Uk = U[:, keep]

        proj = Uk.T @ Z
        num = np.sum(proj * proj, axis=0)

        ratio = np.where(total > 0.0, num / np.maximum(total, 1e-300), 0.0)
        out[:, j] = np.clip(ratio, 0.0, 1.0)

    return out
