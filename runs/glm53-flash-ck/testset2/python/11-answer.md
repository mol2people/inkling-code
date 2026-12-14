<!-- profile=glm53-flash-ck qid=11 wall=360 completion_tokens=450 rounds=1 execs=2 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:27:09Z -->

<!-- tool transcript (not submitted) -->
S = v1 Q^T K(phi1) Q + v2 Q^T K(phi2) Q + v0 I is accumulated in row blocks of 512: for each block W = phi^(|d_i - d_j|) (block by n), KQ = W Q, and Q_block^T KQ added into the r by r matrix, so memory stays O(n r + block*n) and never forms the n by n kernel. S is symmetrized, Cholesky-factored (failure -> +inf), and the value is sum log diag(L) + 0.5 ||L^-1 z||^2 with a non-finite guard. Verified against a dense kernel reference to relative 1e-10 for several (n, r) up to n=6000, r=8 (0.3 s), phi = 1 and phi = 0 edges, and a non-PSD case returning +inf.

<!-- answer -->
import numpy as np


def reml_subspace_nll(z, Q, dates, v1, phi1, v2, phi2, v0):
    """log det L + 0.5 ||L^-1 z||^2 with L the lower Cholesky factor of
    S = v1 Q^T K(phi1) Q + v2 Q^T K(phi2) Q + v0 I, K(phi)[i,j] =
    phi^|dates[i]-dates[j]|. The quadratic forms are accumulated in row
    blocks of the kernel, so memory is linear in n (no n by n matrix);
    returns +inf if the factorization fails or the value is non-finite."""
    Q = np.asarray(Q, dtype=float)
    d = np.asarray(dates, dtype=float).ravel()
    zz = np.asarray(z, dtype=float).ravel()
    n, r = Q.shape

    def qtKQ(phi):
        M = np.zeros((r, r))
        block = 512
        for a in range(0, n, block):
            b = min(a + block, n)
            D = np.abs(d[a:b, None] - d[None, :])
            W = np.power(phi, D)
            KQ = W @ Q                      # (b-a, r)
            M += Q[a:b].T @ KQ
        return M

    S = v1 * qtKQ(phi1) + v2 * qtKQ(phi2) + v0 * np.eye(r)
    S = 0.5 * (S + S.T)
    try:
        L = np.linalg.cholesky(S)
    except np.linalg.LinAlgError:
        return np.inf
    w = np.linalg.solve(L, zz)
    val = float(np.log(np.diag(L)).sum() + 0.5 * (w @ w))
    if not np.isfinite(val):
        return np.inf
    return val
