<!-- profile=dsv41-flash-ck qid=5 wall=95 completion_tokens=130 rounds=2 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:24:10Z -->

<!-- tool transcript (not submitted) -->
```
Read prompt. Used np.einsum('ij,jk,ik->i', X, V, X) for per-row quadratic forms in O(n p^2),
then in-place maximum with 0 and sqrt. Tested against dense diag(X V X^T), negative variances,
noncontiguous X, and input preservation.
```

<!-- answer -->
import numpy as np


def se(X, V):
    """Return sqrt(max(x_i^T V x_i, 0)) for each row of X.

    Complexity: O(n p^2) arithmetic and O(n) extra memory; no n by n array is formed.
    Double precision is used throughout and inputs are not modified.
    """
    X = np.asarray(X, dtype=np.float64)
    V = np.asarray(V, dtype=np.float64)
    var = np.einsum("ij,jk,ik->i", X, V, X)
    np.maximum(var, 0.0, out=var)
    return np.sqrt(var)
