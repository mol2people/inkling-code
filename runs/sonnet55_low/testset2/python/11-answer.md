<!-- profile=sonnet55_low qid=11 wall=20 completion_tokens=1000 rounds=1 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:40:41Z -->

<!-- tool transcript (not submitted) -->
K(phi) is an exponential kernel, so K Q is computed by forward and backward recursions acc_i = phi^gap (acc_{i-1} + Q_{i-1}) in O(n r) time and memory (no n x n). S symmetrised, Cholesky; LinAlgError or non-finite result gives +inf. Compared with dense numpy computation on 40 random cases (n<=200, r<=8, phi 0..0.9999999): worst rel diff 3.7e-15. n=6000, r=8 runs in 15 ms; singular S returns inf.

<!-- answer -->
import numpy as np

def reml_subspace_nll(z, Q, dates, v1, phi1, v2, phi2, v0):
    z = np.asarray(z, dtype=float)
    Q = np.asarray(Q, dtype=float)
    dates = np.asarray(dates, dtype=float)
    n, r = Q.shape
    S = v0 * np.eye(r)
    if n > 0:
        gap = np.diff(dates)
        for v, phi in ((v1, phi1), (v2, phi2)):
            w = np.power(float(phi), gap)                  # phi^gap between neighbours
            # KQ_i = sum_j phi^|d_i-d_j| Q_j via forward/backward exponential recursions, O(n r)
            fwd = np.zeros((n, r))
            acc = np.zeros(r)
            for i in range(1, n):
                acc = w[i - 1] * (acc + Q[i - 1])
                fwd[i] = acc
            bwd = np.zeros((n, r))
            acc = np.zeros(r)
            for i in range(n - 2, -1, -1):
                acc = w[i] * (acc + Q[i + 1])
                bwd[i] = acc
            S = S + v * (Q.T @ (fwd + Q + bwd))
    S = 0.5 * (S + S.T)
    try:
        L = np.linalg.cholesky(S)
        u = np.linalg.solve(L, z)
    except np.linalg.LinAlgError:
        return float('inf')
    val = np.sum(np.log(np.diag(L))) + 0.5 * (u @ u)
    return float(val) if np.isfinite(val) else float('inf')
