<!-- profile=opus55-medium qid=12 wall=68 completion_tokens=4000 rounds=7 execs=4 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:44:44Z -->

<!-- tool transcript (not submitted) -->
Z = solve(L, Q.T Y.T); per frequency D=[cos,sin](2*pi*mod(f*(t-t0),1)), W = solve(L, Q.T D) batched over all f; batched thin SVD of W (m,r,2); explained energy = sum over kept left singular vectors of (U^T z)^2; divide by ||z||^2, 0 where energy==0; clip [0,1]. Found: with Q orthogonal to the intercept, f=0 pair is numerically rank zero but W has ~1e-16 noise, and the purely relative 1e-10 cutoff keeps noise and returns spurious R^2 up to 0.30. Added absolute floor max(n,r)*eps*||D||/sigma_min(L) in addition to the relative 1e-10 rule. Tested vs independent lstsq-based reference (diff ~1e-15 at nonzero f), rank-zero constructed basis, rank-one (f=0, intercept not removed), r=0, r=1, zero-energy row, exact-fit row (=1), warnings-as-errors.

<!-- answer -->
import numpy as np

def spectrum(t, Q, L, f, Y):
    t = np.asarray(t, dtype=float)
    Q = np.asarray(Q, dtype=float)
    L = np.asarray(L, dtype=float)
    f = np.atleast_1d(np.asarray(f, dtype=float))
    Y = np.asarray(Y, dtype=float)
    B, m, r = Y.shape[0], f.size, Q.shape[1]
    out = np.zeros((B, m))
    if r == 0 or B == 0:
        return out
    Z = np.linalg.solve(L, Q.T @ Y.T)                       # (r, B)
    energy = np.einsum('rb,rb->b', Z, Z)
    cyc = np.mod(np.outer(f, t - t[0]), 1.0)                # (m, n)
    ang = 2.0 * np.pi * cyc
    D = np.stack([np.cos(ang), np.sin(ang)], axis=-1)      # (m, n, 2)
    QD = np.einsum('nr,mnk->mrk', Q, D)                     # (m, r, 2)
    W = np.linalg.solve(L, QD.transpose(1, 0, 2).reshape(r, 2 * m))
    W = W.reshape(r, m, 2).transpose(1, 0, 2)               # (m, r, 2)
    U, s, _ = np.linalg.svd(W, full_matrices=False)         # U (m, r, kk), s (m, kk)
    smax = s.max(axis=1, keepdims=True) if s.shape[1] else np.zeros((m, 1))
    # absolute floor at rounding level of the whitened design (rank-zero pairs)
    smin_L = np.linalg.svd(L, compute_uv=False).min()
    dnorm = np.sqrt(np.einsum('mnk,mnk->m', D, D))[:, None]
    floor = max(t.size, r) * np.finfo(float).eps * dnorm / smin_L
    keep = (s > 1e-10 * smax) & (s > floor)
    P = np.einsum('mrk,rb->mbk', U, Z)                      # (m, B, kk)
    expl = np.einsum('mbk,mk->bm', P * P, keep.astype(float))
    pos = energy > 0
    out[pos] = expl[pos] / energy[pos, None]
    return np.clip(out, 0.0, 1.0)
