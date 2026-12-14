<!-- profile=glm53-flash-ck qid=12 wall=900 completion_tokens=900 rounds=3 execs=8 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:20:29Z -->

<!-- tool transcript (not submitted) -->
Whitened signals W = solve(L, Q^T Y^T) (r by B) computed once; per frequency the whitened cos/sin regressors a_c, a_s = solve(L, Q^T c/s) are stacked into an r by 2 design A, its SVD is taken, and signals are projected onto left singular vectors with singular values strictly above 1e-10 times the largest; partial R^2 = explained/total energy with 0 when total energy is exactly zero. Rank zero (empty projection) and rank one fall out naturally. No explicit inverse, no normal equations, no n by n arrays. Verified against an independent normal-equations reference on full-rank frequencies (agree to 7e-16), against explicit 1-D projections for r=1, exact rank-zero and zero-transformed-energy constructions, and a Fortran-order Y slice.

<!-- answer -->
import numpy as np

def spectrum(t, Q, L, f, Y):
    """Partial R^2 (B, len(f)) of whitened signals on whitened cos/sin
    regressors per frequency. Signals and regressors are mapped to residual
    coordinates Q^T x and whitened by solving with the lower Cholesky factor L.
    Per harmonic pair the design A = [a_c, a_s] (r by 2) is decomposed by SVD
    and signals projected onto left singular vectors with singular values
    strictly above 1e-10 times the largest; R^2 = explained / total transformed
    energy, zero for zero total energy. O(len(f) * (n r + r B)) time, no n by n
    arrays, no explicit inverse or normal equations."""
    t = np.asarray(t, dtype=float).ravel()
    Q = np.asarray(Q, dtype=float)
    L = np.asarray(L, dtype=float)
    f = np.asarray(f, dtype=float).ravel()
    Y = np.asarray(Y, dtype=float)
    n, r = Q.shape
    B = Y.shape[0]
    W = np.linalg.solve(L, Q.T @ Y.T)          # (r, B) whitened signals
    tot = np.einsum('ib,ib->b', W, W)
    out = np.zeros((B, f.size), dtype=float)
    e = t - t[0]
    two_pi = 2.0 * np.pi
    for j in range(f.size):
        c = np.cos(two_pi * f[j] * e)
        s = np.sin(two_pi * f[j] * e)
        a_c = np.linalg.solve(L, Q.T @ c)
        a_s = np.linalg.solve(L, Q.T @ s)
        A = np.column_stack((a_c, a_s))
        expl = np.zeros(B)
        if A.size:
            U, sv, _ = np.linalg.svd(A, full_matrices=False)
            if sv.size:
                Uk = U[:, sv > 1e-10 * sv[0]]
                if Uk.shape[1]:
                    proj = Uk.T @ W
                    expl = np.einsum('ib,ib->b', proj, proj)
        with np.errstate(divide='ignore', invalid='ignore'):
            r2 = np.where(tot > 0.0, expl / tot, 0.0)
        out[:, j] = r2
    return out
