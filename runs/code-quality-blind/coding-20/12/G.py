import numpy as np


def spectrum(t, Q, L, f, Y):
    """Partial R^2 per signal row and frequency on whitened residual coordinates.

    Complexity: O(n r (1 + len(f)) + len(f) r^2 + B r len(f)) time, with O(n len(f)
    + B len(f)) extra memory; no explicit inverse, normal equations, or n by n arrays
    are formed. Uses double precision and preserves inputs.
    """
    t = np.asarray(t, dtype=np.float64)
    Q = np.asarray(Q, dtype=np.float64)
    L = np.asarray(L, dtype=np.float64)
    f = np.asarray(f, dtype=np.float64)
    Y = np.asarray(Y, dtype=np.float64)
    r = Q.shape[1]
    B = Y.shape[0]
    nf = f.size
    if r == 0 or B == 0:
        return np.zeros((B, nf), dtype=np.float64)
    W = np.linalg.solve(L, Q.T @ Y.T)  # r by B whitened residual coordinates
    energy = np.sum(W * W, axis=0)
    ang = (2.0 * np.pi) * np.outer(f, t - t[0])
    C = np.cos(ang)
    S = np.sin(ang)
    ZC = np.linalg.solve(L, Q.T @ C.T)  # r by nf whitened cosine designs
    ZS = np.linalg.solve(L, Q.T @ S.T)  # r by nf whitened sine designs
    out = np.zeros((B, nf), dtype=np.float64)
    WT = W.T
    for j in range(nf):
        D = np.column_stack((ZC[:, j], ZS[:, j]))
        U, sv, _ = np.linalg.svd(D, full_matrices=False)
        if sv.size == 0 or sv[0] == 0.0:
            continue
        keep = sv > 1e-10 * sv[0]
        if not np.any(keep):
            continue
        Uk = U[:, keep]
        proj = WT @ Uk
        pe = np.sum(proj * proj, axis=1)
        nz = energy > 0.0
        out[nz, j] = pe[nz] / energy[nz]
    return np.clip(out, 0.0, 1.0)