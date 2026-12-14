<!-- profile=inkling-pi qid=15 wall=119.1s completion_tokens=7118 rounds=3 execs=2 mode=agentic repl=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T06:31:21 -->
<!-- tool transcript (not submitted) -->
```
>>> import numpy as np

def _solve_lower(L, R):
    # L lower triangular, solve L Y = R
    p = L.shape[0]
    R = np.asarray(R)
    Y = np.empty_like(R)
    k = R.shape[1] if R.ndim == 2 else 1
    # handle vector R by treating as (p,1)
    if R.ndim == 1:
        R = R.reshape(p, 1)
        Y = np.empty_like(R)
    for j in range(p):
        if j == 0:
            Y[j] = R[j] / L[j, j]
        else:
            Y[j] = (R[j] - L[j, :j] @ Y[:j]) / L[j, j]
    return Y

def _solve_upper(U, R):
    # U upper triangular, solve U Y = R
    p = U.shape[0]
    R = np.asarray(R)
    if R.ndim == 1:
        R = R.reshape(p, 1)
    Y = np.empty_like(R)
    for j in range(p - 1, -1, -1):
        if j == p - 1:
            Y[j] = R[j] / U[j, j]
        else:
            Y[j] = (R[j] - U[j, j + 1:] @ Y[j + 1:]) / U[j, j]
    return Y

def ols_hc3(X, y):
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float).ravel()
    n, p = X.shape
    if y.shape[0] != n:
        raise ValueError("y must have length n")
    G = X.T @ X
    L = np.linalg.cholesky(G)
    W = _solve_lower(L, X.T)          # p x n: L^{-1} X^T
    theta = _solve_upper(L.T, (W @ y).reshape(p, 1))[:, 0]
    h = np.sum(W * W, axis=0)
    h = np.clip(h, 0.0, 0.99)
    resid = y - X @ theta
    w = resid * resid / ((1.0 - h) ** 2)
    B = _solve_upper(L.T, W)          # p x n: G^{-1} X^T
    C = B.T                           # n x p: X G^{-1}
    cov = B @ (C * w[:, None])
    cov = 0.5 * (cov + cov.T)
    df = int(n - p)
    return theta, cov, resid, df

# Reference
def reference(X, y):
    Xt = X.T
    G = Xt @ X
    Ginv = np.linalg.inv(G)
    theta = Ginv @ Xt @ y
    resid = y - X @ theta
    W = Xt @ Ginv @ X[:, None] # not convenient; skip
    # compute leverage row-wise
    h = np.array([X[i] @ Ginv @ X[i] for i in range(len(y))])
    h = np.clip(h, 0, 0.99)
    cov = Ginv @ Xt @ np.diag(resid**2 / (1-h)**2) @ X @ Ginv
    return theta, cov, resid, h

rng = np.random.default_rng(0)
for trial in range(5):
    n = 30; p = 4
    X = rng.normal(size=(n, p))
    y = rng.normal(size=n)
    theta, cov, resid, df = ols_hc3(X, y)
    t_ref, c_ref, r_ref, h_ref = reference(X, y)
    print("trials", trial, "theta err", np.max(np.abs(theta - t_ref)), "cov err", np.max(np.abs(cov - c_ref)), "resid err", np.max(np.abs(resid - r_ref)), "df", df, "h max", h_ref.max())

Traceback (most recent call last):
  File "/Users/bulat/Documents/inkling-code/repl_worker.py", line 44, in run
    exec(compile(tree, "<repl>", "exec"), G)
  File "<repl>", line 75, in <module>
  File "<repl>", line 62, in reference
ValueError: matmul: Input operand 1 has a mismatch in its core dimension 0, with gufunc signature (n?,k),(k,m?)->(n?,m?) (size 4 is different from 30)

[error raised]
>>> def reference(X, y):
    Xt = X.T
    G = Xt @ X
    Ginv = np.linalg.inv(G)
    theta = Ginv @ Xt @ y
    resid = y - X @ theta
    h = np.array([X[i] @ Ginv @ X[i] for i in range(len(y))])
    h = np.clip(h, 0, 0.99)
    cov = Ginv @ Xt @ np.diag(resid**2 / (1-h)**2) @ X @ Ginv
    return theta, cov, resid, h

rng = np.random.default_rng(0)
for trial in range(5):
    n = 40; p = 5
    X = rng.normal(size=(n, p))
    y = rng.normal(size=n)
    theta, cov, resid, df = ols_hc3(X, y)
    t_ref, c_ref, r_ref, h_ref = reference(X, y)
    print("trial", trial, "theta err", np.max(np.abs(theta - t_ref)), "cov err", np.max(np.abs(cov - c_ref)), "resid err", np.max(np.abs(resid - r_ref)), "df", df, "max h", h_ref.max())

trial 0 theta err 1.1102230246251565e-16 cov err 4.163336342344337e-17 resid err 4.440892098500626e-16 df 35 max h 0.2920007896030755
trial 1 theta err 5.551115123125783e-17 cov err 2.7755575615628914e-17 resid err 2.220446049250313e-16 df 35 max h 0.34653266741789834
trial 2 theta err 1.6653345369377348e-16 cov err 1.9081958235744878e-17 resid err 2.7755575615628914e-16 df 35 max h 0.2650543847668325
trial 3 theta err 1.1102230246251565e-16 cov err 2.7755575615628914e-17 resid err 3.3306690738754696e-16 df 35 max h 0.2940499140395156
trial 4 theta err 2.7755575615628914e-17 cov err 8.326672684688674e-17 resid err 2.220446049250313e-16 df 35 max h 0.3440021233051736

```
<!-- answer -->
import numpy as np


def _solve_lower(L, R):
    p = L.shape[0]
    R = np.asarray(R)
    if R.ndim == 1:
        R = R.reshape(p, 1)
    Y = np.empty_like(R)
    for j in range(p):
        if j == 0:
            Y[j] = R[j] / L[j, j]
        else:
            Y[j] = (R[j] - L[j, :j] @ Y[:j]) / L[j, j]
    return Y


def _solve_upper(U, R):
    p = U.shape[0]
    R = np.asarray(R)
    if R.ndim == 1:
        R = R.reshape(p, 1)
    Y = np.empty_like(R)
    for j in range(p - 1, -1, -1):
        if j == p - 1:
            Y[j] = R[j] / U[j, j]
        else:
            Y[j] = (R[j] - U[j, j + 1:] @ Y[j + 1:]) / U[j, j]
    return Y


def ols_hc3(X, y):
    """Return (theta, cov, resid, df) for full-column-rank X."""
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float).ravel()
    n, p = X.shape
    if y.shape[0] != n:
        raise ValueError("y must have length n")

    G = X.T @ X
    L = np.linalg.cholesky(G)          # lower Cholesky, G = L L^T
    W = _solve_lower(L, X.T)           # W = L^{-1} X^T, shape (p, n)

    theta = _solve_upper(L.T, (W @ y).reshape(p, 1))[:, 0]
    h = np.sum(W * W, axis=0)
    h = np.clip(h, 0.0, 0.99)
    resid = y - X @ theta
    w = resid * resid / ((1.0 - h) ** 2)

    B = _solve_upper(L.T, W)           # B = G^{-1} X^T, shape (p, n)
    C = B.T                            # C = X G^{-1}, shape (n, p)
    cov = B @ (C * w[:, None])
    cov = 0.5 * (cov + cov.T)

    df = int(n - p)
    return theta, cov, resid, df