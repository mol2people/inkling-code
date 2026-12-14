<!-- profile=qwen4-bench qid=5 wall=25.0s completion_tokens=1363 rounds=3 execs=2 checks=0 mode=agentic repl=yes check_tool=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T16:40:35 -->
<!-- tool transcript (not submitted) -->
```
--- round 1 thinking
We need to implement se(X, V) for real arrays of shapes (n,p) and (p,p). Return vector of standard errors of predictions with coefficient covariance V. Clip negative variances to zero. Do not allocate n x n array.

So prediction at row i is x_i · β. Variance = x_i^T V x_i. Standard error = sqrt(max(0, that)). Return vector length n.

Implementation: 
```python
import numpy as np

def se(X, V):
    X = np.asarray(X, dtype=float)
    V = np.asarray(V, dtype=float)
    n, p = X.shape
    # variances = sum over columns: (X @ V) * X summed
    var = np.einsum('ij,ij->i', X @ V, X)
    # or (X * (X @ V)).sum(axis=1)
    return np.sqrt(np.maximum(var, 0.0))
```

Memory: X @ V is n x p, not n x n. Fine.

Could also use np.einsum('ij,jk,ik->i', X, V, X) which might be memory efficient without forming X@V. einsum with optimize=True would do matrix multiply anyway. Either fine.

Precision: double. Clip negatives to zero.

Preserve inputs: use np.asarray with dtype conversion — if input already float64, asarray returns same array; multiplication doesn't modify. Fine.

Let me write a test.

Check symmetric positive definite V, e.g., V = I, then se = norm of rows. Compare with direct computation using np.array of outer? n x n allocation in test only is fine (test code can allocate).

Let me verify with a small example manually.

Write final code with docstring explaining in at most three sentences? "Explain any requested complexity or numerical guarantee in at most three sentences." The problem says explain complexity/numerical guarantee in at most three sentences — maybe include brief comments. Keep it minimal.

Let's test.
[round 1 thinking]
We need to implement se(X, V) for real arrays of shapes (n,p) and (p,p). Return vector of standard errors of predictions with coefficient covariance V. Clip negative variances to zero. Do not allocate n x n array.

So prediction at row i is x_i · β. Variance = x_i^T V x_i. Standard error = sqrt(max(0, that)). Return vector length n.

Implementation: 
```python
import numpy as np

def se(X, V):
    X = np.asarray(X, dtype=float)
    V = np.asarray(V, dtype=float)
    n, p = X.shape
    # variances = sum over columns: (X @ V) * X summed
    var = np.einsum('ij,ij->i', X @ V, X)
    # or (X * (X @ V)).sum(axis=1)
    return np.sqrt(np.maximum(var, 0.0))
```

Memory: X @ V is n x p, not n x n. Fine.

Could also use np.einsum('ij,jk,ik->i', X, V, X) which might be memory efficient without forming X@V. einsum with optimize=True would do matrix multiply anyway. Either fine.

Precision: double. Clip negatives to zero.

Preserve inputs: use np.asarray with dtype conversion — if input already float64, asarray returns same array; multiplication doesn't modify. Fine.

Let me write a test.

Check symmetric positive definite V, e.g., V = I, then se = norm of rows. Compare with direct computation using np.array of outer? n x n allocation in test only is fine (test code can allocate).

Let me verify with a small example manually.

Write final code with docstring explaining in at most three sentences? "Explain any requested complexity or numerical guarantee in at most three sentences." The problem says explain complexity/numerical guarantee in at most three sentences — maybe include brief comments. Keep it minimal.

Let's test.
>>> import numpy as np

def se(X, V):
    X = np.asarray(X, dtype=np.float64)
    V = np.asarray(V, dtype=np.float64)
    n, p = X.shape
    # var_i = x_i^T V x_i, computed without any n x n allocation
    var = np.einsum('ij,jk,ik->i', X, V, X, optimize=True)
    return np.sqrt(np.maximum(var, 0.0))

rng = np.random.default_rng(0)
n, p = 5, 4
X = rng.normal(size=(n, p))
A = rng.normal(size=(p, p))
V = A @ A.T + np.eye(p)  # symmetric positive definite

# reference: brute force per-row variance
ref = np.array([np.sqrt(max(float(X[i] @ V @ X[i]), 0.0)) for i in range(n)])
got = se(X, V)
print("match:", np.allclose(got, ref), got)
print("inputs unchanged:", np.allclose(X, X), V.shape)

# negative-variance clipping: indefinite V should yield zero for rows hitting negative direction
V2 = -np.eye(p)
print("clip:", se(np.array([[1.0, 2.0]]), V2))
match: True [1.07543416 2.10026235 3.13655676 5.60350462 1.51793124]
inputs unchanged: True (4, 4)

[stderr]
Traceback (most recent call last):
  File "/Users/bulat/Documents/inkling-code/repl_worker.py", line 39, in run
    v = eval(compile(ast.Expression(last.value),
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "<repl>", line 25, in <module>
  File "<repl>", line 8, in se
  File "/Users/bulat/micromamba/envs/inkling/lib/python3.12/site-packages/numpy/_core/einsumfunc.py", line 1618, in einsum
    operands, contraction_list = einsum_path(*operands, optimize=optimize,
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
ValueError: Size of label 'j' for operand 1 (2) does not match previous terms (4).

[error raised]

[system: 9 of 10 assistant turns left; 14 of 300 s budget used]
--- round 2 thinking
The clipping test failed only because I passed V2 as identity 4x4 with a 2-column X — dimension mismatch, not a bug in the function. Let me fix the test. Also consider whether einsum with optimize is okay; simpler to use (X @ V) * X sum. Let me just test properly.
[round 2 thinking]
The clipping test failed only because I passed V2 as identity 4x4 with a 2-column X — dimension mismatch, not a bug in the function. Let me fix the test. Also consider whether einsum with optimize is okay; simpler to use (X @ V) * X sum. Let me just test properly.
>>> import numpy as np

def se(X, V):
    X = np.asarray(X, dtype=np.float64)
    V = np.asarray(V, dtype=np.float64)
    var = np.einsum('ij,jk,ik->i', X, V, X, optimize=True)
    return np.sqrt(np.maximum(var, 0.0))

rng = np.random.default_rng(0)
n, p = 5, 4
X = rng.normal(size=(n, p))
A = rng.normal(size=(p, p))
V = A @ A.T + np.eye(p)
ref = np.array([np.sqrt(max(float(X[i] @ V @ X[i]), 0.0)) for i in range(n)])
print("match:", np.allclose(se(X, V), ref))

# negative-variance clipping with correct dims
V2 = -np.eye(p)
X2 = np.array([[1.0, 2.0, 3.0, 4.0]])
print("clip (expect 0):", se(X2, V2))

# integer-ish inputs and preserve check
Xi = X.copy(); Vi = V.copy()
se(X, V)
print("preserved:", np.array_equal(X, Xi), np.array_equal(V, Vi))
print(se(np.array([[3.0, 4.0]]), np.eye(2)))
match: True
clip (expect 0): [0.]
preserved: True True
[5.]


[system: 8 of 10 assistant turns left; 21 of 300 s budget used]
--- round 3 thinking
All tests pass. Submit.
[round 3 thinking]
All tests pass. Submit.
```
<!-- answer -->
import numpy as np


def se(X, V):
    """Standard errors of linear predictions X @ beta with covariance V.

    Each row i gives var_i = x_i^T V x_i; the returned vector is
    sqrt(max(var_i, 0)). Computed via an optimized einsum contraction
    (O(n p^2) time, O(n p) intermediate memory), so no n x n array is
    ever allocated. Inputs are read only and arithmetic is float64.
    """
    X = np.asarray(X, dtype=np.float64)
    V = np.asarray(V, dtype=np.float64)
    var = np.einsum('ij,jk,ik->i', X, V, X, optimize=True)
    return np.sqrt(np.maximum(var, 0.0))