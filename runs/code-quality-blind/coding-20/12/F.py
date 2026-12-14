import numpy as np

def spectrum(t, Q, L, f, Y):
    """Partial R^2 per (signal, frequency) for the whitened residual spectrum.

    The transformed signal z = L^{-1} Q^T y and the identically transformed
    cosine/sine regressors are regressed per frequency via the SVD of the
    2-regressor design; explained energy is the norm of the projection of z
    onto left singular vectors with singular value > 1e-10 * largest, divided
    by the transformed energy ||z||^2 (zero when that energy is zero).
    """
    t = np.asarray(t, dtype=np.float64)
    Q = np.asarray(Q, dtype=np.float64)
    L = np.asarray(L, dtype=np.float64)
    f = np.asarray(f, dtype=np.float64)
    Y = np.asarray(Y, dtype=np.float64)

    B = Y.shape[0]
    # transformed signals: Z[b] = L^{-1} Q^T y_b  (B x r)
    C = Y @ Q
    Z = np.linalg.solve(L, C.T).T
    total = np.einsum('ij,ij->i', Z, Z)      # transformed energy per signal

    tau = t - t[0]
    out = np.zeros((B, f.size), dtype=np.float64)
    for k in range(f.size):
        w = 2.0 * np.pi * f[k] * tau
        c = np.linalg.solve(L, Q.T @ np.cos(w))   # transformed cosine
        s = np.linalg.solve(L, Q.T @ np.sin(w))   # transformed sine
        M = np.column_stack((c, s))               # r x 2 design
        U, sv, _ = np.linalg.svd(M)
        rank = int(np.sum(sv > 1e-10 * sv[0]))
        Ur = U[:, :rank]                          # left singular vectors
        proj = Z @ Ur                              # B x rank
        expl = np.einsum('ij,ij->i', proj, proj)   # explained energy
        out[:, k] = np.divide(expl, total, out=np.zeros_like(total),
                              where=total > 0)
    return out