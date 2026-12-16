<!-- profile=gpt-oss-120b-ck qid=12 ts=2026-12-16T15:03:00 -->
<!-- answer -->
import numpy as np

def spectrum(t, Q, L, f, Y):
    """Whitened partial R² for each frequency.
    t : (n,) increasing days
    Q : (n, r) orthonormal residual basis
    L : (r, r) lower Cholesky of whitening matrix (nonsingular)
    f : (m,) frequencies (cycles/day)
    Y : (B, n) raw signals
    Returns (B, m) array of explained fractions.
    """
    t = np.asarray(t, dtype=np.float64)
    Q = np.asarray(Q, dtype=np.float64)
    L = np.asarray(L, dtype=np.float64)
    f = np.asarray(f, dtype=np.float64)
    Y = np.asarray(Y, dtype=np.float64)
    # Transform signals: residual coordinates then whiten
    # residual = Q.T @ y.T  ==> Y @ Q (B, r)
    transformed = Y @ Q
    # whiten using solve(L, transformed.T) -> (r, B)
    whitened = np.linalg.solve(L, transformed.T).T  # (B, r)
    # pre‑compute transformed cosine/sine for each frequency
    dt = t - t[0]
    B, r = whitened.shape
    m = f.size
    result = np.empty((B, m), dtype=np.float64)
    for idx, freq in enumerate(f):
        ang = 2 * np.pi * freq * dt
        cos_vec = np.cos(ang)
        sin_vec = np.sin(ang)
        # transform and whiten same way as Y
        c = cos_vec @ Q  # (r,)
        s = sin_vec @ Q
        c_w = np.linalg.solve(L, c)
        s_w = np.linalg.solve(L, s)
        G = np.stack((c_w, s_w), axis=1)  # (r, 2)
        # project each whitened signal onto span{c_w, s_w}
        # Use SVD to handle rank deficiencies
        U, svals, _ = np.linalg.svd(G, full_matrices=False)
        mask = svals > 1e-10 * svals.max() if svals.max() > 0 else np.array([], dtype=bool)
        if mask.any():
            U_keep = U[:, mask]
            proj = whitened @ U_keep @ U_keep.T
        else:
            proj = np.zeros_like(whitened)
        energy_total = np.sum(whitened ** 2, axis=1)
        energy_expl = np.sum(proj ** 2, axis=1)
        # avoid division by zero
        with np.errstate(divide='ignore', invalid='ignore'):
            r2 = np.where(energy_total > 0, energy_expl / energy_total, 0.0)
        result[:, idx] = r2
    return result
