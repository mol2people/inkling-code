<!-- profile=inkling-pi qid=15 wall=115.4s completion_tokens=6380 rounds=3 execs=2 mode=agentic repl=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T04:50:21 -->
<!-- tool transcript (not submitted) -->
```
>>> import numpy as np

def _solve_lower(L, B):
    n, m = B.shape
    Y = np.empty_like(B)
    for j in range(m):
        col = Y[:, j]
        for i in range(n):
            s = B[i, j]
            if i > 0:
                s -= L[i, :i] @ col[:i]
            col[i] = s / L[i, i]
    return Y

def reml(y, X, A, D, s):
    y = np.asarray(y, dtype=float).reshape(-1)
    X = np.asarray(X, dtype=float)
    A = np.asarray(A, dtype=float)
    D = np.asarray(D, dtype=float)
    n, p = X.shape
    V = np.exp(s) * A + D
    L = np.linalg.cholesky(V)
    W = _solve_lower(L, y[:, None])[:, 0]
    Z = _solve_lower(L, X)
    Q, R = np.linalg.qr(Z, mode='reduced')
    U = Q.T @ W
    res_energy = float(np.dot(W, W) - np.dot(U, U))
    res_energy = max(res_energy, 0.0)
    logV = 2.0 * np.sum(np.log(np.diag(L)))
    logXX = 2.0 * np.sum(np.log(np.abs(np.diag(R))))
    nll = 0.5*logV - 0.5*logXX + 0.5*res_energy + 0.5*(n-p)*np.log(2*np.pi)
    return float(nll)

def brute(y, X, A, D, s):
    V = np.exp(s)*A + D
    Vt = np.linalg.inv(V)
    quad = y @ Vt @ y
    XtVin = X.T @ Vt @ X
    # adjust fixed effect term
    coefs = np.linalg.solve(XtVin, X.T @ Vt @ y)
    resid = y - X @ coefs
    q_resid = resid @ Vt @ resid
    logV = np.linalg.slogdet(V)[1]
    logC = np.linalg.slogdet(XtVin)[1]
    n, p = X.shape
    nll = 0.5*logV - 0.5*logC + 0.5*q_resid + 0.5*(n-p)*np.log(2*np.pi)
    return nll, quad, logV, logC

rng = np.random.default_rng(0)
n = 9; p = 3
A = rng.normal(size=(n, n)); A = A@A.T + np.eye(n)*2
D = rng.normal(size=(n, n)); D = D@D.T + np.eye(n)*1.5
X = rng.normal(size=(n, p))
Acond = np.linalg.inv(A)
# fixed-effect well-conditioned
s = 0.3
y = X @ rng.normal(size=p) + rng.normal(size=n)
print(reml(y, X, A, D, s), brute(y, X, A, D, s))

20.46776404714034 (np.float64(20.46776404714034), np.float64(3.1991536950448816), np.float64(26.89866614996358), np.float64(-2.7780778895749445))

>>> for seed in range(5):
    rng = np.random.default_rng(seed)
    n = 7; p = 2
    A = rng.normal(size=(n, n)); A = A@A.T + np.eye(n)
    D = rng.normal(size=(n, n)); D = D@D.T + np.eye(n)*2
    X = rng.normal(size=(n, p))
    y = X @ rng.normal(size=p) + rng.normal(size=n)
    s = 0.2
    print(reml(y, X, A, D, s), brute(y, X, A, D, s)[0], abs(reml(y,X,A,D,s)-brute(y,X,A,D,s)[0]))

14.710026761729518 14.710026761729518 0.0
13.776505297406057 13.77650529740606 1.7763568394002505e-15
14.344583617686435 14.344583617686435 0.0
15.881603271609663 15.881603271609663 0.0
16.068979974238687 16.068979974238687 0.0

```
<!-- answer -->
import numpy as np


def _solve_lower(L, B):
    n, m = B.shape
    Y = np.empty_like(B)
    for j in range(m):
        col = Y[:, j]
        for i in range(n):
            s = B[i, j]
            if i > 0:
                s -= L[i, :i] @ col[:i]
            col[i] = s / L[i, i]
    return Y


def reml(y, X, A, D, s):
    y = np.asarray(y, dtype=float).reshape(-1)
    X = np.asarray(X, dtype=float)
    A = np.asarray(A, dtype=float)
    D = np.asarray(D, dtype=float)
    n, p = X.shape

    V = np.exp(s) * A + D
    L = np.linalg.cholesky(V)

    W = _solve_lower(L, y[:, None])[:, 0]
    Z = _solve_lower(L, X)

    Q, R = np.linalg.qr(Z, mode='reduced')
    U = Q.T @ W
    res_energy = float(np.dot(W, W) - np.dot(U, U))
    if res_energy < 0.0:
        res_energy = 0.0

    logV = 2.0 * np.sum(np.log(np.diag(L)))
    logXX = 2.0 * np.sum(np.log(np.abs(np.diag(R))))

    nll = 0.5 * logV - 0.5 * logXX + 0.5 * res_energy + 0.5 * (n - p) * np.log(2.0 * np.pi)
    return float(nll)
