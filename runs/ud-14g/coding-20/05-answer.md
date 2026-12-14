<!-- profile=inkling-pi qid=5 wall=17.9s completion_tokens=964 rounds=2 execs=1 mode=agentic repl=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T13:13:58 -->
<!-- tool transcript (not submitted) -->
```
--- round 1 thinking
We need to implement se(X, V): standard errors of predictions with coefficient covariance V. Given X shape (n,p) and V shape (p,p). Predictions: ŷ = X β, variance of ŷ_i = x_i^T V x_i. Standard error = sqrt(max(x_i^T V x_i, 0)).

No n×n array. Compute via: for each i, x_i^T V x_i. Efficient: diag(X @ V @ X.T) would allocate n×n. Instead compute per-row quadratic forms: e.g., Y = X @ V (n×p), then se = sqrt(sum(Y * X, axis=1)). That uses n×p arrays.

Clip negative variances to zero: max(var, 0).

Vector of standard errors: shape (n,).

Maybe they want se = sqrt(diag(X V X^T)). Provide code with docstring, maybe complexity O(n p^2). Explanation at most three sentences — but this is code submission; we can include comments.

Let's write the solution and test.
[round 1 thinking]
We need to implement se(X, V): standard errors of predictions with coefficient covariance V. Given X shape (n,p) and V shape (p,p). Predictions: ŷ = X β, variance of ŷ_i = x_i^T V x_i. Standard error = sqrt(max(x_i^T V x_i, 0)).

No n×n array. Compute via: for each i, x_i^T V x_i. Efficient: diag(X @ V @ X.T) would allocate n×n. Instead compute per-row quadratic forms: e.g., Y = X @ V (n×p), then se = sqrt(sum(Y * X, axis=1)). That uses n×p arrays.

Clip negative variances to zero: max(var, 0).

Vector of standard errors: shape (n,).

Maybe they want se = sqrt(diag(X V X^T)). Provide code with docstring, maybe complexity O(n p^2). Explanation at most three sentences — but this is code submission; we can include comments.

Let's write the solution and test.
>>> import numpy as np

rng = np.random.default_rng(0)
n, p = 50, 8
X = rng.normal(size=(n, p))
A = rng.normal(size=(p, p))
V = A @ A.T + np.eye(p) * 0.5

def se(X, V):
    X = np.asarray(X, dtype=np.float64)
    V = np.asarray(V, dtype=np.float64)
    Y = X @ V
    var = np.einsum('ij,ij->i', Y, X)
    var = np.maximum(var, 0.0)
    return np.sqrt(var)

# reference with n x n
ref = np.sqrt(np.maximum(np.einsum('ij,jk,ik->i', X, V, X), 0.0))
out = se(X, V)
ref2 = np.sqrt(np.maximum(np.diag(X @ V @ X.T), 0.0))
print(np.max(np.abs(out - ref)))
print(np.max(np.abs(out - ref2)))
print(out.shape)

3.552713678800501e-15
1.7763568394002505e-15
(50,)


[system: 9 of 10 assistant turns left; 11 of 900 s budget used]
--- round 2 thinking
Works. Edge cases: V symmetric? Not required; formula X V X^T uses both. Clipping negative variances handles numerical negatives from non-PSD V? Actually non-PSD V can give genuinely negative variances; the spec says clip negative variances to zero. Fine.

Also preserve inputs: don't modify inputs. We don't. Submit.
[round 2 thinking]
Works. Edge cases: V symmetric? Not required; formula X V X^T uses both. Clipping negative variances handles numerical negatives from non-PSD V? Actually non-PSD V can give genuinely negative variances; the spec says clip negative variances to zero. Fine.

Also preserve inputs: don't modify inputs. We don't. Submit.
```
<!-- answer -->
import numpy as np

def se(X, V):
    """Standard errors of predictions X @ beta with coefficient covariance V (shapes (n,p), (p,p)).

    Returns a vector of length n: se_i = sqrt(max(x_i^T V x_i, 0)).
    Uses an n x p intermediate (X @ V) rather than an n by n array; O(n p^2).
    Inputs are not modified.
    """
    X = np.asarray(X, dtype=np.float64)
    V = np.asarray(V, dtype=np.float64)
    Y = X @ V
    var = np.einsum('ij,ij->i', Y, X)
    var = np.maximum(var, 0.0)
    return np.sqrt(var)
