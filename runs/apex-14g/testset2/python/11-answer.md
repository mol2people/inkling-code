<!-- profile=inkling-pi qid=11 wall=162.1s completion_tokens=9601 rounds=7 execs=6 mode=agentic repl=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T06:19:13 -->
<!-- tool transcript (not submitted) -->
```
>>> import numpy as np

# Reference: dense
def reml_subspace_nll_dense(z, Q, dates, v1, phi1, v2, v0):
    Q = np.asarray(Q, dtype=float)
    dates = np.asarray(dates, dtype=float)
    z = np.asarray(z, dtype=float)
    n = Q.shape[0]; r = Q.shape[1]
    S = np.zeros((r, r))
    for (v, phi) in [(v1, phi1), (v2, phi2)]:
        if v == 0.0:
            continue
        K = np.power(phi, np.abs(dates[:, None] - dates[None, :]))
        S = S + v * (Q.T @ K @ Q)
    S = S + v0 * np.eye(r)
    if not np.all(np.isfinite(S)):
        return np.inf
    # Cholesky lower via numpy (may raise)
    try:
        L = np.linalg.cholesky(S)  # returns upper actually? check
        # use scipy-free: use numpy's lower? numpy only upper. Use scipy if available
    except Exception as e:
        return np.inf
    return None  # marker

(no output)
>>> import numpy as np

def _chol_lower(A):
    n = A.shape[0]
    L = np.zeros((n, n))
    for i in range(n):
        for j in range(i + 1):
            s = A[i, j] - np.sum(L[i, :j] * L[j, :j])
            if i == j:
                if not np.isfinite(s) or s <= 0.0:
                    return None
                L[i, i] = np.sqrt(s)
            else:
                L[i, j] = s / L[j, j]
    return L

def reml_subspace_nll_dense(z, Q, dates, v1, phi1, v2, v0):
    Q = np.asarray(Q, dtype=float)
    dates = np.asarray(dates, dtype=float)
    z = np.asarray(z, dtype=float)
    n = Q.shape[0]; r = Q.shape[1]
    S = np.zeros((r, r))
    for (v, phi) in [(v1, phi1), (v2, phi2)]:
        if v == 0.0:
            continue
        K = np.power(phi, np.abs(dates[:, None] - dates[None, :]))
        S = S + v * (Q.T @ K @ Q)
    S = S + v0 * np.eye(r)
    L = _chol_lower(S)
    if L is None:
        return np.inf
    # forward solve L x = z
    x = np.zeros(r)
    for i in range(r):
        s = z[i] - np.dot(L[i, :i], x[:i])
        x[i] = s / L[i, i]
    if not np.all(np.isfinite(x)):
        return np.inf
    logdet = np.sum(np.log(np.diag(L)))
    nll = logdet + 0.5 * np.dot(x, x)
    if not np.isfinite(nll):
        return np.inf
    return nll

print("reference ready")

reference ready

>>> def reml_subspace_nll(z, Q, dates, v1, phi1, v2, v0):
    Q = np.asarray(Q, dtype=float)
    dates = np.asarray(dates, dtype=float)
    z = np.asarray(z, dtype=float).reshape(-1)
    n, r = Q.shape
    S = np.zeros((r, r))
    block = 128
    for (v, phi) in [(v1, phi1), (v2, phi2)]:
        if v == 0.0:
            continue
        W = np.zeros((n, r))
        for start in range(0, n, block):
            stop = min(start + block, n)
            d = dates[start:stop, None] - dates[None, :]
            K = np.power(phi, np.abs(d))
            W[start:stop] = K @ Q
        S = S + v * (Q.T @ W)
    S = S + v0 * np.eye(r)
    L = _chol_lower(S)
    if L is None:
        return np.inf
    x = np.zeros(r)
    for i in range(r):
        s = z[i] - np.dot(L[i, :i], x[:i])
        x[i] = s / L[i, i]
    if not np.all(np.isfinite(x)):
        return np.inf
    logdet = np.sum(np.log(np.diag(L)))
    nll = logdet + 0.5 * np.dot(x, x)
    if not np.isfinite(nll):
        return np.inf
    return float(nll)

# Test
rng = np.random.default_rng(0)
for trial in range(5):
    n = rng.integers(1, 30)
    r = int(rng.integers(1, 8))
    dates = np.sort(rng.random(n) * 5.0)
    # orthonormal Q
    Q = rng.normal(size=(n, r))
    Q, _ = np.linalg.qr(Q)
    z = rng.normal(size=r)
    v1 = rng.random() * 2
    v2 = rng.random() * 2
    v0 = 0.5 + rng.random()
    phi1 = 0.1 + rng.random()
    phi2 = 0.1 + rng.random()
    ref = reml_subspace_nll_dense(z, Q, dates, v1, phi1, v2, v0)
    fast = reml_subspace_nll(z, Q, dates, v1, phi1, v2, v0)
    print(trial, ref, fast, abs(ref-fast) if np.isfinite(ref) else "")

0 1.8863039001224604 1.8863039001224609 4.440892098500626e-16
1 4.005351732232371 4.00535173223237 8.881784197001252e-16
2 3.490108992694964 3.4901089926949638 4.440892098500626e-16
3 3.5284654922241265 3.5284654922241265 0.0
4 3.7442662339846926 3.744266233984692 4.440892098500626e-16

>>> import time
n = 6000
r = 8
dates = np.sort(np.random.default_rng(1).random(n) * 20.0)
Q = np.random.default_rng(2).normal(size=(n, r))
Q, _ = np.linalg.qr(Q)
z = np.random.default_rng(3).normal(size=r)
v1, v2, v0 = 1.3, 0.7, 0.9
phi1, phi2 = 0.8, 0.95

t0 = time.time()
fast = reml_subspace_nll(z, Q, dates, v1, phi1, v2, v0)
t1 = time.time()
print("fast:", fast, "time:", t1 - t0)

t0 = time.time()
ref = reml_subspace_nll_dense(z, Q, dates, v1, phi1, v2, v0)
t1 = time.time()
print("ref:", ref, "time:", t1 - t0)
print("abs diff:", abs(fast - ref), "rel:", abs(fast - ref)/abs(ref))

fast: 8.327572894188231 time: 0.42382287979125977
ref: 8.327572894188231 time: 0.6405127048492432
abs diff: 0.0 rel: 0.0

>>> for (phi, name) in [(0.0, "phi=0"), (1.0, "phi=1"), (0.999999, "phi~1")]:
    dates = np.array([0.0, 0.5, 1.5])
    Q = np.eye(3, 2)[:, :2] if False else np.random.default_rng(4).normal(size=(3,2))
    Q, _ = np.linalg.qr(Q)
    z = np.ones(2)
    print(name, "ref:", reml_subspace_nll_dense(z, Q, dates, 1.0, phi, 0.5, 0.3), "fast:", reml_subspace_nll(z, Q, dates, 1.0, phi, 0.5, 0.3))

# singular S -> inf
dates = np.linspace(0, 1, 5)
Q, _ = np.linalg.qr(np.random.default_rng(5).normal(size=(5,2)))
z = np.ones(2)
# v0 = 0, v1=v2=0 -> S=0 -> cholesky fails
print("zero S:", reml_subspace_nll(z, Q, dates, 0.0, 0.5, 0.0, 1.0))  # v0=1? hmm use v0=0
print("zero S2:", reml_subspace_nll(z, Q, dates, 0.0, 0.5, 0.0, 0.0))

# z non-finite
print("nan z:", reml_subspace_nll(np.array([np.nan, 1.0]), Q, dates, 1.0, 0.5, 0.0, 0.3))

# r=1
dates = np.array([0.0, 1.0])
Q = np.array([[1.0],[0.0]])
print("r=1:", reml_subspace_nll(np.array([1.0]), Q, dates, 1.0, 0.5, 0.0, 1.0))

phi=0 ref: 1.0801053550833717 fast: 1.0801053550833717
phi=1 ref: 1.1880871377866742 fast: 1.1880871377866742
phi~1 ref: 1.1880861218497878 fast: 1.1880861218497878
zero S: 1.0
zero S2: inf
nan z: inf
r=1: 0.5965735902799727

>>> worst = 0.0
for t in range(3):
    n = 6000
    r = 8
    dates = np.sort(np.random.default_rng(10+t).random(n) * 15.0)
    Q = np.random.default_rng(20+t).normal(size=(n, r))
    Q, _ = np.linalg.qr(Q)
    z = np.random.default_rng(30+t).normal(size=r)
    v1 = 0.5 + np.random.default_rng(t).random()
    v2 = 0.5 + np.random.default_rng(t+5).random()
    v0 = 0.3 + np.random.default_rng(t+9).random()
    phi1 = 0.6 + np.random.default_rng(t+2).random()*0.3
    phi2 = 0.3 + np.random.default_rng(t+3).random()*0.6
    ref = reml_subspace_nll_dense(z, Q, dates, v1, phi1, v2, v0)
    fast = reml_subspace_nll(z, Q, dates, v1, phi1, v2, v0)
    rel = abs(fast-ref)/max(1.0, abs(ref))
    worst = max(worst, rel)
    print("rel:", rel)
print("worst rel:", worst)

rel: 1.4097844355499404e-16
rel: 1.9603860717268098e-16
rel: 2.198205306225795e-16
worst rel: 2.198205306225795e-16

```
<!-- answer -->
import numpy as np


def _chol_lower(A):
    n = A.shape[0]
    L = np.zeros((n, n))
    for i in range(n):
        for j in range(i + 1):
            s = A[i, j] - np.sum(L[i, :j] * L[j, :j])
            if i == j:
                if not np.isfinite(s) or s <= 0.0:
                    return None
                L[i, i] = np.sqrt(s)
            else:
                L[i, j] = s / L[j, j]
    return L


def reml_subspace_nll(z, Q, dates, v1, phi1, v2, v0):
    """Log-normalizer term log(det(L)) + 0.5 * ||L^{-1} z||^2 for S = v1*Q^T K(phi1) Q + v2*Q^T K(phi2) Q + v0*I.
    Complexity O(n^2 * r) time (r <= 8, r = Q.shape[1]) and O(n * r) memory; no n x n matrix is formed.
    Return +inf if Cholesky factorization fails or the result is non-finite.
    """
    Q = np.asarray(Q, dtype=float)
    dates = np.asarray(dates, dtype=float)
    z = np.asarray(z, dtype=float).reshape(-1)
    n, r = Q.shape
    S = np.zeros((r, r))
    block = 128
    for (v, phi) in [(v1, phi1), (v2, phi2)]:
        if v == 0.0:
            continue
        W = np.zeros((n, r))
        for start in range(0, n, block):
            stop = min(start + block, n)
            d = dates[start:stop, None] - dates[None, :]
            K = np.power(phi, np.abs(d))
            W[start:stop] = K @ Q
        S = S + v * (Q.T @ W)
    S = S + v0 * np.eye(r)
    if not np.all(np.isfinite(S)):
        return np.inf
    L = _chol_lower(S)
    if L is None:
        return np.inf
    x = np.zeros(r)
    for i in range(r):
        s = z[i] - np.dot(L[i, :i], x[:i])
        x[i] = s / L[i, i]
    if not np.all(np.isfinite(x)):
        return np.inf
    logdet = np.sum(np.log(np.diag(L)))
    nll = logdet + 0.5 * np.dot(x, x)
    if not np.isfinite(nll):
        return np.inf
    return float(nll)