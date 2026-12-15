import numpy as np

def spectrum(t,Q,L,f,Y):
    t = np.asarray(t, dtype=float).reshape(-1)
    Q = np.asarray(Q, dtype=float)
    L = np.asarray(L, dtype=float)
    f = np.asarray(f, dtype=float).reshape(-1)
    Y = np.asarray(Y, dtype=float)

    r = Q.shape[1]
    B = Y.shape[0]
    if r == 0:
        W = np.zeros((0, B), dtype=float)
    else:
        Z = Q.T @ Y.T
        W = np.linalg.solve(L, Z)

    tau = t - t[0]
    out = np.zeros((B, f.size), dtype=float)
    denom = np.sum(W * W, axis=0)

    for j, freq in enumerate(f):
        phase = 2.0 * np.pi * freq * tau
        c = np.cos(phase)
        s = np.sin(phase)
        if r == 0:
            out[:, j] = 0.0
            continue

        X = np.column_stack([
            np.linalg.solve(L, Q.T @ c),
            np.linalg.solve(L, Q.T @ s),
        ])
        U, S, _ = np.linalg.svd(X, full_matrices=False)
        if S.size == 0:
            continue
        largest = S[0]
        if not np.isfinite(largest) or largest <= 0.0:
            continue
        kept = S > 1e-10 * largest
        coeff = U[:, kept].T @ W
        energy = np.einsum('ij,ij->j', coeff, coeff)

        nonzero = denom > 0.0
        if np.any(nonzero):
            out[nonzero, j] = energy[nonzero] / denom[nonzero]

    return out
