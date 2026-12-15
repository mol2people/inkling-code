import numpy as np


def spectrum(t, Q, L, f, Y):
    """Partial R^2 spectrum of whitened residual signals.

    For each column y of Y the residual coordinates are c = Q^T y and the
    whitened coordinates are w = L^{-1} c (obtained by triangular solve, never
    by forming L^{-1}).  At each frequency the elapsed-time cosine and sine are
    transformed identically (Q^T then the same triangular solve), their SVD left
    singular vectors with singular values strictly above 1e-10 * largest are used
    as an orthonormal projector basis, and the returned entry is the explained
    fraction of the whitened signal energy (zero when that energy is zero).
    """
    t = np.asarray(t, dtype=np.float64)
    Q = np.asarray(Q, dtype=np.float64)
    L = np.asarray(L, dtype=np.float64)
    f = np.asarray(f, dtype=np.float64)
    Y = np.asarray(Y, dtype=np.float64)

    B = Y.shape[0]
    t0 = t[0]

    # Whitened signal coordinates: W = (L^{-1} Q^T Y^T)^T, shape (B, r).
    W = np.linalg.solve(L, Q.T @ Y.T).T
    energy = np.sum(W * W, axis=1)

    out = np.zeros((B, f.size), dtype=np.float64)
    for j, fj in enumerate(f):
        phase = 2.0 * np.pi * fj * (t - t0)
        X = np.linalg.solve(L, Q.T @ np.column_stack((np.cos(phase), np.sin(phase))))
        U, S, _ = np.linalg.svd(X, full_matrices=False)
        if S.size == 0 or S[0] <= 0.0:
            continue  # rank zero: no projection
        keep = S > 1e-10 * S[0]
        if not keep.any():
            continue  # numerical rank zero
        Uk = U[:, keep]
        A = W @ Uk
        expl = np.sum(A * A, axis=1)
        ratio = np.zeros(B, dtype=np.float64)
        np.divide(expl, energy, out=ratio, where=(energy > 0.0))
        out[:, j] = ratio
    return out
