<!-- profile=inkling-pi qid=5 wall=32.2s completion_tokens=1558 rounds=4 execs=3 mode=agentic repl=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T04:35:47 -->
<!-- tool transcript (not submitted) -->
```
>>> import numpy as np
X = np.random.default_rng(0).normal(size=(5,3))
A = np.random.default_rng(1).normal(size=(3,3))
V = A @ A.T
var = np.einsum('ij,jk,ik->i', X, V, X)
print(var)
print((X @ V * X).sum(axis=1))
print(np.sqrt(np.maximum(X @ V * X, 0).sum(axis=1)))

[0.18977254 0.33262978 2.83112345 3.08485409 9.78797155]
[0.18977254 0.33262978 2.83112345 3.08485409 9.78797155]
[0.51687281 0.69765374 1.93885749 1.77225531 3.1285734 ]

>>> def se(X, V):
    X = np.asarray(X, dtype=np.float64)
    V = np.asarray(V, dtype=np.float64)
    var = np.einsum('ij,jk,ik->i', X, V, X)
    # or (X @ V * X).sum(axis=1)
    var = np.maximum(var, 0.0)
    return np.sqrt(var)

# test full
n,p = 4,3
rng = np.random.default_rng(2)
X = rng.normal(size=(n,p))
V = rng.normal(size=(p,p)); V = V + V.T
for M in (V, np.triu(V)):
    full = np.sqrt(np.maximum((X @ M) @ X.T.T, 0))  # not exactly diag
var_full = np.einsum('ij,jk,ik->i', X, V, X)
print(se(X,V), np.sqrt(np.maximum(var_full,0)))
# n=0 edge
print(se(np.zeros((0,p)), V))

Traceback (most recent call last):
  File "/Users/bulat/Documents/inkling-code/repl_worker.py", line 37, in run
    exec(compile(ast.Module(body=head, type_ignores=[]),
  File "<repl>", line 15, in <module>
ValueError: matmul: Input operand 1 has a mismatch in its core dimension 0, with gufunc signature (n?,k),(k,m?)->(n?,m?) (size 4 is different from 3)

[error raised]
>>> rng = np.random.default_rng(2)
n,p = 4,3
X = rng.normal(size=(n,p))
V = rng.normal(size=(p,p)); V = V + V.T
var_full = np.einsum('ij,jk,ik->i', X, V, X)
ref = np.sqrt(np.maximum(var_full,0))
print(se(X,V))
print(ref)
print(np.allclose(se(X,V), ref))
print(se(np.zeros((0,p)), V))

[0.         0.47197272 0.63742075 1.75456825]
[0.         0.47197272 0.63742075 1.75456825]
True
[]

```
<!-- answer -->
import numpy as np

def se(X, V):
    """Standard errors of predictions (X @ beta) given coefficient covariance V.

    X: real array (n, p); V: real array (p, p) (symmetric covariance).
    Returns an (n,) float array: sqrt(max(X_i^T V X_i, 0)) for each row i.
    Never forms the n x n matrix X V X^T: cost is O(n p^2) time and O(n p + p^2) memory.
    """
    X = np.asarray(X, dtype=np.float64)
    V = np.asarray(V, dtype=np.float64)
    var = np.einsum('ij,jk,ik->i', X, V, X)   # var[i] = X[i] @ V @ X[i]
    return np.sqrt(np.maximum(var, 0.0))
