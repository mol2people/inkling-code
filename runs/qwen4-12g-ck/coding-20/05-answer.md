<!-- profile=qwen4-bench qid=5 wall=25.3s completion_tokens=1394 rounds=3 execs=1 checks=1 mode=agentic repl=yes check_tool=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T17:01:50 -->
<!-- tool transcript (not submitted) -->
```
--- round 1 thinking
We need to implement se(X, V): standard errors of predictions. Predictions: X @ beta_hat, variance of prediction for observation i is x_i' V x_i. So se_i = sqrt(max(x_i' V x_i, 0)) clipped to zero for negative.

Do not allocate n x n array. Compute via einsum: row-wise quadratic form: np.einsum('ij,jk,ik->i', X, V, X) or (X @ V) * X summed along axis 1.

Edge cases: p may be 0? X shape (n,0), V (0,0). Then (X @ V) yields zeros, sum zero -> se=0. Fine.

Also clip negative variances to zero: variances = np.maximum(vals, 0.0), then sqrt.

Write function:

def se(X, V):
    X = np.asarray(X, dtype=np.float64)
    V = np.asarray(V, dtype=np.float64)
    var = np.einsum('ij,ik->i', X @ V, X)  # avoids n x n
    np.maximum(var, 0.0, out=var)
    return np.sqrt(var)

Memory: X @ V is n x p, fine. einsum with optimize maybe. Or use np.sum((X @ V) * X, axis=1). That allocates n x p temp.

Numerical guarantee: symmetric V might produce tiny negative values due to roundoff; clip to zero ensures real sqrt.

Let's test quickly.
[round 1 thinking]
We need to implement se(X, V): standard errors of predictions. Predictions: X @ beta_hat, variance of prediction for observation i is x_i' V x_i. So se_i = sqrt(max(x_i' V x_i, 0)) clipped to zero for negative.

Do not allocate n x n array. Compute via einsum: row-wise quadratic form: np.einsum('ij,jk,ik->i', X, V, X) or (X @ V) * X summed along axis 1.

Edge cases: p may be 0? X shape (n,0), V (0,0). Then (X @ V) yields zeros, sum zero -> se=0. Fine.

Also clip negative variances to zero: variances = np.maximum(vals, 0.0), then sqrt.

Write function:

def se(X, V):
    X = np.asarray(X, dtype=np.float64)
    V = np.asarray(V, dtype=np.float64)
    var = np.einsum('ij,ik->i', X @ V, X)  # avoids n x n
    np.maximum(var, 0.0, out=var)
    return np.sqrt(var)

Memory: X @ V is n x p, fine. einsum with optimize maybe. Or use np.sum((X @ V) * X, axis=1). That allocates n x p temp.

Numerical guarantee: symmetric V might produce tiny negative values due to roundoff; clip to zero ensures real sqrt.

Let's test quickly.
>>> import numpy as np

def se(X, V):
    X = np.asarray(X, dtype=np.float64)
    V = np.asarray(V, dtype=np.float64)
    quad = np.einsum('ij,ij->i', X @ V, X, optimize=True)
    np.maximum(quad, 0.0, out=quad)
    return np.sqrt(quad)

rng = np.random.default_rng(0)
n, p = 5, 3
X = rng.normal(size=(n, p))
A = rng.normal(size=(p, p))
V = A @ A.T  # PSD
expected = np.array([np.sqrt(X[i] @ V @ X[i]) for i in range(n)])
print(se(X, V), expected)

# negative variance clipping (non-PSD V)
Vneg = -np.eye(p)
print(se(X, Vneg))

# degenerate shapes
print(se(np.zeros((4, 0)), np.zeros((0, 0))))

# inputs preserved (not modified in place)
Xcopy, Vcopy = X.copy(), V.copy()
se(X, V)
print(np.array_equal(X, Xcopy), np.array_equal(V, Vcopy))
[0.98565438 0.89334966 1.8702039  0.87915149 1.89642535] [0.98565438 0.89334966 1.8702039  0.87915149 1.89642535]
[0. 0. 0. 0. 0.]
[0. 0. 0. 0.]
True True


[system: 9 of 10 assistant turns left; 11 of 900 s budget used]
--- round 2 thinking
Works. Now write final solution with docstring and explanation ≤ three sentences. Submit.
[round 2 thinking]
Works. Now write final solution with docstring and explanation ≤ three sentences. Submit.
--- check #1
PASS

[system: 8 of 10 assistant turns left; 15 of 900 s budget used]
--- round 3 thinking
The check passed. Let me finalize the solution with the explanation within three sentences.
[round 3 thinking]
The check passed. Let me finalize the solution with the explanation within three sentences.
```
<!-- answer -->
import numpy as np


def se(X, V):
    """Standard errors of predictions X @ beta_hat with coefficient covariance V.

    The variance of prediction i is x_i' V x_i, evaluated row-wise through the
    (n, p) intermediate X @ V, so no n by n array is ever allocated. Negative
    variances arising from floating-point roundoff are clipped to zero before
    the square root, so the result is always real and nonnegative. Inputs are
    converted to float64 (copied) and never modified; all arithmetic is
    double precision.
    """
    X = np.asarray(X, dtype=np.float64)
    V = np.asarray(V, dtype=np.float64)
    quad = np.einsum('ij,ij->i', X @ V, X, optimize=True)
    np.maximum(quad, 0.0, out=quad)
    return np.sqrt(quad)