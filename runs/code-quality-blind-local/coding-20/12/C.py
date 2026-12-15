import numpy as np

def _solve_lower_tri(L, U):
    # Solve L z = u for lower-triangular L, without forming any inverse.
    # U has shape (r, k); returns z of shape (r, k).
    r = L.shape[0]
    z = np.zeros_like(U)
    for i in range(r):
        off = L[i, :i] @ z[:i] if i > 0 else np.zeros(U.shape[1])
        z[i] = (U[i] - off) / L[i, i]
    return z

def spectrum(t, Q, L, f, Y):
    # Residual coords Q.T(.), then whitened by lower-triangular solve with L.
    # Each frequency whiten-regresses transformed cosine/sine; partial R^2 is the
    # fraction of transformed energy explained by the left singular vectors of the
    # harmonic pair with singular values > 1e-10 * largest (per harmonic pair);
    # zero transformed energy maps to 0. Rank zero/one handled by mask.
    # Work O(n*r*B + len(f)*(n*r + r*r)), memory O(r*B).
    t = np.asarray(t, dtype=np.float64)
    Q = np.asarray(Q, dtype=np.float64)
    L = np.asarray(L, dtype=np.float64)
    Y = np.asarray(Y, dtype=np.float64)
    f = np.asarray(f, dtype=np.float64).ravel()

    tau = t - t[0]
    S = _solve_lower_tri(L, Q.T @ Y.T)       # whitened signals, r x B
    B = Y.shape[0]
    R2 = np.zeros((B, f.size), dtype=np.float64)
    tot = np.sum(S * S, axis=0)              # transformed energy per signal

    for j, freq in enumerate(f):
        w = 2.0 * np.pi * freq
        c = np.cos(w * tau)
        s = np.sin(w * tau)
        Mc = _solve_lower_tri(L, Q.T @ c[:, None])[:, 0]
        Ms = _solve_lower_tri(L, Q.T @ s[:, None])[:, 0]
        M = np.column_stack([Mc, Ms])        # r x 2 harmonic pair

        U_, sv, _ = np.linalg.svd(M, full_matrices=False)
        if sv.size == 0 or sv[0] <= 0.0:
            continue                         # rank zero: explained 0
        mask = sv > 1e-10 * sv[0]
        if mask.any():
            Uk = U_[:, mask]
            explained = np.sum((Uk.T @ S) ** 2, axis=0)
            R2[:, j] = np.where(tot > 0.0, explained / np.where(tot > 0.0, tot, 1.0), 0.0)
    return R2
