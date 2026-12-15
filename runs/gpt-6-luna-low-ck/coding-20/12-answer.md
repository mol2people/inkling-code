<!-- profile=gpt-6-luna-low-ck qid=12 ts=2026-12-15T13:27:52+01:00 -->
<!-- answer -->
import numpy as np

def spectrum(t, Q, L, f, Y):
    t = np.asarray(t, dtype=np.float64)
    Q = np.asarray(Q, dtype=np.float64)
    L = np.asarray(L, dtype=np.float64)
    f = np.asarray(f, dtype=np.float64)
    Y = np.asarray(Y, dtype=np.float64)
    B, n = Y.shape
    r = Q.shape[1]
    result = np.zeros((B, f.size), dtype=np.float64)
    if r == 0:
        return result
    coords = Q.T @ Y.T
    whitened = np.linalg.solve(L, coords)
    energies = np.sum(whitened * whitened, axis=0)
    elapsed = t - t[0]
    for j, freq in enumerate(f):
        phase = 2.0 * np.pi * freq * elapsed
        harmonic = np.column_stack((np.cos(phase), np.sin(phase)))
        design = np.linalg.solve(L, Q.T @ harmonic)
        u, s, _ = np.linalg.svd(design, full_matrices=False)
        if s.size:
            keep = s > 1e-10 * s[0]
            u = u[:, keep]
        else:
            u = u[:, :0]
        if u.shape[1]:
            fitted = u.T @ whitened
            explained = np.sum(fitted * fitted, axis=0)
            np.divide(explained, energies, out=result[:, j], where=energies > 0)
    return np.clip(result, 0.0, 1.0)
