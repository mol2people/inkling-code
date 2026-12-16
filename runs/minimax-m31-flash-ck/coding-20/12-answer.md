<!-- profile=minimax-m31-flash-ck qid=12 ts=2026-12-16T00:52:49+01:00 -->
<!-- answer -->
import numpy as np


def spectrum(t, Q, L, f, Y):
    """Partial R^2 of each harmonic pair in whitened residual coordinates.

    The signals Y (B x n) are mapped to residual coordinates Q^T y and then
    whitened by solving L w = Q^T y; the cosine and sine of each frequency
    (in elapsed time relative to t[0]) are transformed the same way.  For each
    frequency the design matrix of the transformed pair is factorised by SVD
    and only the left singular vectors with singular values above
    1e-10 times the largest are kept, so rank zero and rank one designs are
    handled without pseudo-inverses; the partial R^2 is the energy of the
    projection of the transformed signal onto that subspace divided by the
    total transformed energy (zero when that energy is zero).

    Cost is O(n r B + r B |f|) with O(n r + r B) memory; no inverse, normal
    equations or n-by-n projector is used.
    """
    t = np.atleast_1d(np.asarray(t, dtype=np.float64))
    Q = np.asarray(Q, dtype=np.float64)
    L = np.asarray(L, dtype=np.float64)
    f = np.atleast_1d(np.asarray(f, dtype=np.float64))
    Y = np.asarray(Y, dtype=np.float64)

    B = Y.shape[0]
    W = np.linalg.solve(L, Q.T @ Y.T)          # whitened residual coordinates (r, B)
    total = np.einsum('rb,rb->b', W, W)

    elapsed = t - t[0]
    out = np.zeros((B, f.size), dtype=np.float64)
    for j in range(f.size):
        ang = 2.0 * np.pi * f[j] * elapsed
        M = np.column_stack((np.cos(ang), np.sin(ang)))       # (n, 2)
        M = np.linalg.solve(L, Q.T @ M)                        # (r, 2)
        U, sv, _ = np.linalg.svd(M, full_matrices=False)
        if sv.size == 0 or not np.isfinite(sv[0]) or sv[0] <= 0.0:
            continue
        keep = sv > 1e-10 * sv[0]
        Uk = U[:, keep]
        proj = Uk @ (Uk.T @ W)                                 # (r, B)
        explained = np.einsum('rb,rb->b', proj, proj)
        with np.errstate(invalid='ignore', divide='ignore'):
            r2 = np.where(total > 0.0, explained / np.where(total > 0.0, total, 1.0), 0.0)
        out[:, j] = np.clip(r2, 0.0, 1.0)
    return out
