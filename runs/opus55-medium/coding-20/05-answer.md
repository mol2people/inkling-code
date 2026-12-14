<!-- profile=opus55-medium qid=5 wall=12 completion_tokens=700 rounds=3 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:43:22Z -->

<!-- tool transcript (not submitted) -->
Row-wise quadratic form diag(X V X^T) = sum((X@V)*X, axis=1) via einsum: O(np^2) time, O(np) memory, no n x n. Clip at 0 then sqrt. Tested vs explicit diag(X V X^T) (err 9e-16), n=0, p=0, indefinite V (clipping), warnings-as-errors.

<!-- answer -->
import numpy as np

def se(X, V):
    X = np.asarray(X, dtype=float)
    V = np.asarray(V, dtype=float)
    var = np.einsum('ij,ij->i', X @ V, X)
    return np.sqrt(np.maximum(var, 0.0))
