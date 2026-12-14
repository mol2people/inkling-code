<!-- profile=inkling-pi qid=5 wall=50.9s completion_tokens=2717 rounds=2 execs=1 mode=agentic max_tokens=16384 temperature=1.0 ts=2026-12-14T03:41:30 -->
<!-- tool transcript (not submitted) -->
```
$ python3 - <<'EOF'
import numpy as np

def se(X, V):
    X = np.asarray(X, dtype=np.float64)
    V = np.asarray(V, dtype=np.float64)
    V = 0.5 * (V + V.T)
    ev, Q = np.linalg.eigh(V)
    ev = np.maximum(ev, 0.0)
    Y = X @ Q
    var = np.sum((Y * Y) * ev, axis=1)
    return np.sqrt(np.maximum(var, 0.0))

# random test
rng = np.random.default_rng(0)
p = 5
L = rng.normal(size=(p, p))
V = L @ L.T
X = rng.normal(size=(7, p))
print(se(X, V))
print(np.sqrt(np.maximum(np.einsum('ni,ij,nj->n', X, V, X), 0)))
# semidefinite test
V2 = np.zeros((p,p)); V2[0,0]=1; V2[1,1]=1
print(se(X, V2))
EOF
[2.51828713 2.04066865 3.70449534 4.34204479 6.11973786 3.97488154
 3.72064038]
[2.51828713 2.04066865 3.70449534 4.34204479 6.11973786 3.97488154
 3.72064038]
[0.74941941 1.03105931 0.74416504 1.96906354 1.49143282 1.26006138
 0.58387005]

```
<!-- answer -->
import numpy as np

def se(X, V):
    """Standard errors of fitted/predicted means at the rows of X.

    X: (n, p) array of predictors; V: (p, p) coefficient covariance.
    Returns (n,) vector of sqrt(x_i^T V x_i), with variances clipped at 0.
    """
    X = np.asarray(X, dtype=np.float64)
    V = np.asarray(V, dtype=np.float64)
    V = 0.5 * (V + V.T)                       # symmetrize
    ev, Q = np.linalg.eigh(V)                 # stable eigensolve for (semi)PD V
    ev = np.maximum(ev, 0.0)                  # clip out-of-range negative eigenvalues
    Y = X @ Q                                 # Y[i,k] = x_i . q_k
    var = np.sum((Y * Y) * ev, axis=1)        # x_i^T Q diag(ev) Q^T x_i
    return np.sqrt(np.maximum(var, 0.0))
