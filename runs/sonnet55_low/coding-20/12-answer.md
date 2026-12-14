<!-- profile=sonnet55_low qid=12 wall=15 completion_tokens=1200 rounds=1 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:36:22Z -->

<!-- tool transcript (not submitted) -->
Whiten Y via solve(L, Q.T Y.T); build cos/sin (nf,r,2) whitened design, batched SVD, keep singular values >1e-10*max per pair, energy fraction = |U^T z|^2/|z|^2, 0 for zero energy, clipped. Verified against mpmath (40 digits) normal-equation reference incl. f=0 (rank 1): max err 5e-15; zero-energy rows give 0; r=1 gives 1; r=0 returns zeros; inputs unchanged.

<!-- answer -->
import numpy as np

def spectrum(t, Q, L, f, Y):
    t = np.asarray(t, dtype=float)
    Q = np.asarray(Q, dtype=float)
    L = np.asarray(L, dtype=float)
    f = np.asarray(f, dtype=float).ravel()
    Y = np.asarray(Y, dtype=float)
    B, nf, r = Y.shape[0], f.size, Q.shape[1]
    out = np.zeros((B, nf))
    if r == 0 or B == 0:
        return out
    Z = np.linalg.solve(L, Q.T @ Y.T)                 # (r, B) whitened signals
    energy = np.einsum('rb,rb->b', Z, Z)
    ang = 2.0 * np.pi * np.outer(f, t - t[0])          # (nf, n)
    D = np.concatenate([np.cos(ang), np.sin(ang)], axis=0).T  # (n, 2nf)
    C = np.linalg.solve(L, Q.T @ D)                    # (r, 2nf)
    C = np.stack([C[:, :nf], C[:, nf:]], axis=-1).transpose(1, 0, 2)  # (nf, r, 2)
    U, s, _ = np.linalg.svd(C, full_matrices=False)    # U (nf, r, k), s (nf, k)
    keep = s > 1e-10 * s[:, :1]
    P = np.einsum('frk,rb->fkb', U, Z)
    num = np.einsum('fkb,fk->fb', P * P, keep.astype(float))
    ok = energy > 0
    out[:, :] = 0.0
    out[ok, :] = (num[:, ok] / energy[ok]).T
    return np.clip(out, 0.0, 1.0)
