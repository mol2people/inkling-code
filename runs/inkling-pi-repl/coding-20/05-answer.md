<!-- profile=inkling-pi qid=5 wall=25.6s completion_tokens=1274 rounds=2 execs=1 mode=agentic repl=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T04:11:53 -->
<!-- tool transcript (not submitted) -->
```
>>> import numpy as np

def se(X, V):
    X = np.asarray(X); V = np.asarray(V)
    var = ((X @ V) * X).sum(axis=1)
    return np.sqrt(np.maximum(var, 0.0))

rng = np.random.default_rng(0)
X = rng.normal(size=(5,3))
A = rng.normal(size=(3,3)); V = A@A.T
var = np.einsum('i,jk->i', np.diagonal(X @ V @ X.T), X)
print(se(X,V))
print(var)
print(np.allclose(se(X,V), np.sqrt(np.maximum(np.diagonal(X@V@X.T),0))))

[0.98565438 0.89334966 1.8702039  0.87915149 1.89642535]
[ -3.42447586  -2.81311675 -12.3288542   -2.72440856 -12.67699461]
True

```
<!-- answer -->
import numpy as np


def se(X, V):
    """Standard errors of predictions with coefficient covariance V.

    For each row x of X, returns sqrt(max(x V x.T, 0)) (a pointwise standard error).
    Runs in O(n*p**2) time with an O(n*p) output and no n x n allocation; variance
    is computed as sum_k x_k * (V @ x)_k, so negative (numerically tiny) variances
    are clipped to zero before the square root. Inputs are not modified.
    """
    X = np.asarray(X)
    V = np.asarray(V)
    var = (X @ V * X).sum(axis=1)
    return np.sqrt(np.maximum(var, 0.0))
