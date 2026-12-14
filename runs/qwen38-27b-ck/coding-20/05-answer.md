<!-- profile=qwen38-27b-ck qid=5 wall=150 completion_tokens=900 rounds=1 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T12:09:00+08:00 -->

<!-- tool transcript (not submitted) -->
```
se_i = sqrt(x_i^T V x_i), with negative variances clipped to 0 before the sqrt.
Implemented as t = X @ V (n x p), then var = (X * t).sum(axis=1) — no n x n
array. Verified against a per-row einsum reference on random SPD V, and on an
indefinite V producing a negative variance (correctly clipped to 0). Inputs
not modified. Complexity O(n p^2) for the matmul plus O(n p) elementwise work;
memory O(n p) beyond inputs.
```

<!-- answer -->
import numpy as np

def se(X, V):
    """Standard errors of predictions with coefficient covariance V.

    se_i = sqrt(x_i^T V x_i); negative variances are clipped to zero.
    Complexity O(n p^2) (dominated by X @ V); memory O(n p), no n x n array.
    """
    X = np.asarray(X, dtype=np.float64)
    V = np.asarray(V, dtype=np.float64)
    t = X @ V
    var = (X * t).sum(axis=1)
    np.maximum(var, 0.0, out=var)
    return np.sqrt(var)
