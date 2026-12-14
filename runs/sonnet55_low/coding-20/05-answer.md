<!-- profile=sonnet55_low qid=5 wall=10 completion_tokens=250 rounds=1 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:36:01Z -->

<!-- tool transcript (not submitted) -->
einsum of (X@V)*X rowwise: O(np^2), O(np) memory, no n x n. Clip at 0. Checked vs per-row x@V@x loop (err 9e-16), negative-definite V gives 0, inputs unchanged, n=0 ok.

<!-- answer -->
import numpy as np

def se(X, V):
    X = np.asarray(X, dtype=float)
    V = np.asarray(V, dtype=float)
    var = np.einsum('ij,ij->i', X @ V, X)  # O(n p^2) time, O(n p) memory
    return np.sqrt(np.maximum(var, 0.0))
