<!-- profile=sonnet55_low qid=9 wall=10 completion_tokens=300 rounds=1 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:36:13Z -->

<!-- tool transcript (not submitted) -->
Reshape beta to (...,k,2); quadratic form expanded with symmetrised off-diagonal; rss broadcast with trailing axis when not scalar; clip [0,1]. Checked against explicit loops (err 1e-16), unbatched/batched/scalar-rss shapes, noncontiguous transposed input, clipping both ends.

<!-- answer -->
import numpy as np

def power(beta, G, rss):
    beta = np.asarray(beta, dtype=float)
    G = np.asarray(G, dtype=float)
    rss = np.asarray(rss, dtype=float)
    b = beta.reshape(beta.shape[:-1] + (-1, 2))
    c, s = b[..., 0], b[..., 1]
    q = c * c * G[:, 0, 0] + (c * s) * (G[:, 0, 1] + G[:, 1, 0]) + s * s * G[:, 1, 1]
    if rss.ndim:
        rss = rss[..., None]
    return np.clip(q / rss, 0.0, 1.0)
