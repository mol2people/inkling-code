<!-- profile=llama33-70b-ck qid=12 ts=2026-12-16T00:32:22+01:00 -->
<!-- answer -->
import numpy as np


def spectrum(t, Q, L, f, Y):
    """Return whitened harmonic partial R² values with shape (B, len(f))."""
    t = np.asarray(t, dtype=np.float64)
    Q = np.asarray(Q, dtype=np.float64)
    L = np.asarray(L, dtype=np.float64)
    f = np.asarray(f, dtype=np.float64)
    Y = np.asarray(Y, dtype=np.float64)

    B, _ = Y.shape
    nf = f.shape[0]
    r = Q.shape[1]
    result = np.zeros((B, nf), dtype=np.float64)
    if r == 0:
        return result

    coords = (Y @ Q).T
    Z = np.linalg.solve(L, coords).T
    total_energy = np.sum(Z * Z, axis=1)

    elapsed = t - t[0]
    for j in range(nf):
        angle = 2.0 * np.pi * f[j] * elapsed
        raw = np.column_stack((np.cos(angle), np.sin(angle)))
        reg = np.linalg.solve(L, Q.T @ raw)
        U, sv, _ = np.linalg.svd(reg, full_matrices=False)
        keep = sv > 1e-10 * sv.max()
        U_keep = U[:, keep]
        coeff = Z @ U_keep
        explained = np.sum(coeff * coeff, axis=1)
        nz = total_energy > 0.0
        if np.any(nz):
            result[nz, j] = np.clip(
                explained[nz] / total_energy[nz], 0.0, 1.0
            )
    return result
