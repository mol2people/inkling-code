<!-- profile=inkling-pi qid=12 wall=325.3s completion_tokens=14705 rounds=7 execs=6 mode=agentic repl=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T05:42:10 -->
<!-- tool transcript (not submitted) -->
```
>>> import numpy as np

def forward_solve_lower(L, X):
    # X shape (r, m); solve L Y = X (lower), returning Y same shape
    r = L.shape[0]
    m = X.shape[1] if X.ndim == 2 else 1
    Y = np.empty_like(X)
    if X.ndim == 2:
        Y = np.empty_like(X)
        for j in range(m):
            Y[:,j] = _forward_solve_lower_col(L, X[:,j])
        return Y
    else:
        return _forward_solve_lower_col(L, X)

def _forward_solve_lower_col(L, b):
    n = b.shape[0]
    x = np.zeros_like(b)
    for i in range(n):
        xi = b[i] - L[i,:i] @ x[:i]
        x[i] = xi / L[i,i]
    return x

def spectrum_naive(t,Q,L,f,Y):
    t=np.asarray(t,dtype=float); Q=np.asarray(Q,dtype=float); L=np.asarray(L,dtype=float); f=np.asarray(f,dtype=float); Y=np.asarray(Y,dtype=float)
    r=Q.shape[1]; n=t.shape[0]; B=Y.shape[0]
    Z = Q.T @ Y.T
    W = forward_solve_lower(L,Z)
    tau = t - t[0]
    out=np.zeros((B,len(f)))
    denom = np.sum(W*W,axis=0)
    for j,freq in enumerate(f):
        phi=2*np.pi*freq*tau
        c=np.cos(phi); s=np.sin(phi)
        Wc=forward_solve_lower(L, Q.T @ c); Ws=forward_solve_lower(L,Q.T @ s)
        X=np.column_stack([Wc,Ws])
        U,S,Vt=np.linalg.svd(X,full_matrices=False)
        if len(S)==0 or S[0] == 0:
            out[:,j]=0; continue
        thr=1e-10*S[0]
        kept=S>thr
        coeff=U[:,kept].T@W
        energy=np.sum(coeff*coeff,axis=0)
        out[:,j]=np.divide(energy,denom,where=denom>0)
    return out

def test():
    rng=np.random.default_rng(0)
    n=37; r=5; B=4; n_f=3
    Q=np.linalg.qr(rng.normal(size=(n,r)))[0]
    L=np.linalg.cholesky(rng.normal(size=(r,r))@rng.normal(size=(r,r)).T+np.eye(r)) # wrong style
    L=np.tril(np.triu(rng.normal(size=(r,r)))) + np.diag(np.abs(rng.normal(size=r))+0.1)
    t=np.sort(rng.normal(size=n)); Y=rng.normal(size=(B,n))
    f=rng.normal(size=n_f)
    out=spectrum_naive(t,Q,L,f,Y)
    return out
print(test().shape)
Traceback (most recent call last):
  File "/Users/bulat/Documents/inkling-code/repl_worker.py", line 39, in run
    v = eval(compile(ast.Expression(last.value),
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "<repl>", line 57, in <module>
  File "<repl>", line 51, in test
  File "/Users/bulat/Documents/inkling-code/.micromamba/env/lib/python3.12/site-packages/numpy/linalg/_linalg.py", line 887, in cholesky
    r = gufunc(a, signature=signature)
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
numpy.linalg.LinAlgError: Matrix is not positive definite

[error raised]
>>> rng=np.random.default_rng(1)
n=37; r=5; B=4; n_f=3
Q=np.linalg.qr(rng.normal(size=(n,r)))[0]
L=np.tril(rng.normal(size=(r,r))) + np.diag(np.abs(rng.normal(size=r))+0.1)
t=np.sort(rng.normal(size=n)); t=t+5
Y=rng.normal(size=(B,n))
f=rng.normal(size=n_f)
out=spectrum_naive(t,Q,L,f,Y)
# baseline direct over kept same math:
print(out[:,0])
print(np.sum(out[:,0]), out[:,0].shape)
# check rank-zero: identical zero Y
print(spectrum_naive(t,Q,L,f,np.zeros((B,n)))[:,0])
[0.9999403  0.99992775 0.99996027 0.9999774 ]
3.999805718702609 (4,)
[0.99991191 0.99997772 0.99993114 0.99958636]

[stderr]
<repl>:44: UserWarning: 'where' used without 'out', expect uninitialized memory in output. If this is intentional, use out=None.

>>> # detailed check on one frequency
j=0; freq=f[j]
phi=2*np.pi*freq*(t-t[0])
c=np.cos(phi); s=np.sin(phi)
Wc=np.linalg.solve(L,Q.T@c); Ws=np.linalg.solve(L,Q.T@s)
X=np.column_stack([Wc,Ws])
U,S,Vt=np.linalg.svd(X,full_matrices=False)
print('S',S)
print('U kept rows norms', np.sum(U*U,axis=0))
Z=Q.T@Y.T
W=np.linalg.solve(L,Z)
denom=np.sum(W*W,axis=0)
for b in range(B):
    coeff=(U.T@W[:,b])
    energy=np.sum(coeff*coeff)
    print('b',b,'denom',denom[b],'energy',energy,'r2',energy/denom[b], 'coeff',coeff)
# direct least squares exact with solve
import numpy.linalg as nla
for b in range(B):
    beta, _, _, _ = nla.lstsq(X, W[:,b], rcond=None)
    yhat=X@beta
    print('ls r2 b',b, np.sum(yhat*yhat)/denom[b], 'beta',beta)
print('W norms', denom)

S [59.97808974  1.42242659]
U kept rows norms [1. 1.]
b 0 denom 4534.34631642788 energy 4534.075637770685 r2 0.9999403048116958 coeff [-67.31196289   1.78193442]
b 1 denom 2989.051569294617 energy 2988.8356082748187 r2 0.9999277493161989 coeff [54.66975943  0.23024452]
b 2 denom 11867.274004167653 energy 11866.80247183642 r2 0.9999602661629732 coeff [108.93202147   0.78560145]
b 3 denom 5711.951791363953 energy 5711.822692181425 r2 0.9999773984117437 coeff [-75.56660485  -1.22919648]
ls r2 b 0 0.9999403048116947 beta [ 0.02779232 -1.68169402]
ls r2 b 1 0.9999277493161984 beta [0.77874869 0.50057527]
ls r2 b 2 0.9999602661629732 beta [1.70781433 0.82883837]
ls r2 b 3 0.9999773984117439 beta [-1.51156131 -0.22204146]
W norms [ 4534.34631643  2989.05156929 11867.27400417  5711.95179136]

>>> U,S,Vt = np.linalg.svd(np.zeros((0,2)), full_matrices=False)
print(S.size, U.size, Vt.size)
print(np.linalg.solve(np.zeros((0,0)), np.zeros((0,3))).shape)

0 0 0
(0, 3)

>>> def spectrum(t,Q,L,f,Y):
    t=np.asarray(t,dtype=float)
    Q=np.asarray(Q,dtype=float)
    L=np.asarray(L,dtype=float)
    f=np.asarray(f,dtype=float)
    Y=np.asarray(Y,dtype=float)
    if t.ndim != 1:
        t=np.ravel(t)
    f=np.atleast_1d(f).astype(float).reshape(-1)
    # validate? not necessary
    r = Q.shape[1]
    B = Y.shape[0]
    Z = Q.T @ Y.T if r > 0 else np.zeros((0, B), dtype=float)
    if r == 0:
        W = np.zeros((0, B), dtype=float)
    else:
        W = np.linalg.solve(L, Z)
    tau = t - t[0]
    out = np.zeros((B, f.size), dtype=float)
    denom = np.sum(W * W, axis=0)
    for j, freq in enumerate(f):
        phase = 2.0 * np.pi * freq * tau
        c = np.cos(phase)
        s = np.sin(phase)
        X = np.column_stack([np.linalg.solve(L, Q.T @ c), np.linalg.solve(L, Q.T @ s)])
        U, S, Vt = np.linalg.svd(X, full_matrices=False)
        if S.size == 0:
            continue
        largest = S[0]
        if not np.isfinite(largest) or largest <= 0.0:
            continue
        kept = S > 1e-10 * largest
        # coefficients of W along kept left singular vectors (shape k_kept x B)
        coeff = U[:, kept].T @ W
        energy = np.einsum('ij,ij->j', coeff, coeff)
        if np.any(denom > 0.0):
            out[:, j] = np.where(denom > 0.0, energy / np.maximum(denom, 1e-300), 0.0)
        else:
            out[:, j] = 0.0
    return out

# repeat test with corrected zero handling
rng=np.random.default_rng(7)
n=41; r=6; B=5; n_f=4
Q=np.linalg.qr(rng.normal(size=(n,r)))[0]
L=np.tril(rng.normal(size=(r,r))) + np.diag(np.abs(rng.normal(size=r))+0.1)
t=np.sort(rng.normal(size=n)) + 10
Y=rng.normal(size=(B,n))
f=rng.normal(size=n_f)
out=spectrum(t,Q,L,f,Y)
zeros=spectrum(t,Q,L,f,np.zeros((B,n)))
print(out.shape, np.all(zeros==0), (out>=0).all(), (out<=1.000001).all())
print(out[:,0])
# singular value-zero frequency: check rank and zero
print(spectrum(t,Q,L,np.array([0.0]),Y)[:,0])

(5, 4) True True True
[0.99839178 0.9998003  0.99965616 0.9900962  0.99832477]
[0.99940573 0.99348503 0.98648549 0.99187832 0.99951783]

>>> def spectrum(t,Q,L,f,Y):
    t = np.asarray(t, dtype=float).reshape(-1)
    Q = np.asarray(Q, dtype=float)
    L = np.asarray(L, dtype=float)
    f = np.asarray(f, dtype=float).reshape(-1)
    Y = np.asarray(Y, dtype=float)
    r = Q.shape[1]
    B = Y.shape[0]
    if r == 0:
        W = np.zeros((0, B), dtype=float)
    else:
        Z = Q.T @ Y.T
        W = np.linalg.solve(L, Z)
    tau = t - t[0]
    out = np.zeros((B, f.size), dtype=float)
    denom = np.sum(W * W, axis=0)
    for j, freq in enumerate(f):
        phase = 2.0 * np.pi * freq * tau
        c = np.cos(phase)
        s = np.sin(phase)
        if r == 0:
            out[:, j] = 0.0
            continue
        Zc = Q.T @ c
        Zs = Q.T @ s
        X = np.column_stack([np.linalg.solve(L, Zc), np.linalg.solve(L, Zs)])
        U, S, _ = np.linalg.svd(X, full_matrices=False)
        if S.size == 0:
            continue
        largest = S[0]
        if not np.isfinite(largest) or largest <= 0.0:
            continue
        kept = S > 1e-10 * largest
        coeff = U[:, kept].T @ W
        energy = np.einsum('ij,ij->j', coeff, coeff)
        nonzero = denom > 0.0
        if np.any(nonzero):
            out[nonzero, j] = energy[nonzero] / denom[nonzero]
    return out

print(spectrum(t,Q,L,f,Y))
print("zero:", spectrum(t,Q,L,f,np.zeros_like(Y)))
print(spectrum(t[[0,1]], np.ones((2,1))*np.sqrt(0.5), np.array([[1.0]]), np.array([0.5]), np.array([[1.0,-1.0]])))
print(spectrum(t[[0,1]], np.ones((2,1))*np.sqrt(0.5), np.array([[1.0]]), np.array([0.0]), np.array([[1.0,1.0]])))

[[0.99839178 0.99995789 0.9987081  0.99919865]
 [0.9998003  0.99963389 0.99989391 0.99929661]
 [0.99965616 0.99917442 0.99976135 0.99875969]
 [0.9900962  0.99875245 0.9905234  0.99694994]
 [0.99832477 0.99986829 0.99859836 0.99910316]]
zero: [[0. 0. 0. 0.]
 [0. 0. 0. 0.]
 [0. 0. 0. 0.]
 [0. 0. 0. 0.]
 [0. 0. 0. 0.]]
[[0.]]
[[1.]]

```
<!-- answer -->
import numpy as np

def spectrum(t,Q,L,f,Y):
    t = np.asarray(t, dtype=float).reshape(-1)
    Q = np.asarray(Q, dtype=float)
    L = np.asarray(L, dtype=float)
    f = np.asarray(f, dtype=float).reshape(-1)
    Y = np.asarray(Y, dtype=float)

    r = Q.shape[1]
    B = Y.shape[0]
    if r == 0:
        W = np.zeros((0, B), dtype=float)
    else:
        Z = Q.T @ Y.T
        W = np.linalg.solve(L, Z)

    tau = t - t[0]
    out = np.zeros((B, f.size), dtype=float)
    denom = np.sum(W * W, axis=0)

    for j, freq in enumerate(f):
        phase = 2.0 * np.pi * freq * tau
        c = np.cos(phase)
        s = np.sin(phase)
        if r == 0:
            out[:, j] = 0.0
            continue

        X = np.column_stack([
            np.linalg.solve(L, Q.T @ c),
            np.linalg.solve(L, Q.T @ s),
        ])
        U, S, _ = np.linalg.svd(X, full_matrices=False)
        if S.size == 0:
            continue
        largest = S[0]
        if not np.isfinite(largest) or largest <= 0.0:
            continue
        kept = S > 1e-10 * largest
        coeff = U[:, kept].T @ W
        energy = np.einsum('ij,ij->j', coeff, coeff)

        nonzero = denom > 0.0
        if np.any(nonzero):
            out[nonzero, j] = energy[nonzero] / denom[nonzero]

    return out