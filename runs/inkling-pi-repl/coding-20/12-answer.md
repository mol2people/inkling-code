<!-- profile=inkling-pi qid=12 wall=257.8s completion_tokens=12485 rounds=8 execs=7 mode=agentic repl=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T04:21:15 -->
<!-- tool transcript (not submitted) -->
```
>>> import numpy as np

def solve_lower_triangular(L, C):
    r, B = L.shape[0], C.shape[1]
    X = np.empty_like(C)
    for i in range(r):
        rhs = C[i, :].copy()
        if i:
            rhs = rhs - L[i, :i] @ X[:i, :]
        X[i, :] = rhs / L[i, i]
    return X

def spectrum(t, Q, L, f, Y):
    t = np.asarray(t, dtype=float)
    Q = np.asarray(Q, dtype=float)
    L = np.asarray(L, dtype=float)
    f = np.asarray(f, dtype=float)
    Y = np.asarray(Y, dtype=float)
    n = t.shape[0]
    r = Q.shape[1]
    B = Y.shape[0]
    elapsed = t - t[0]

    coords = Q.T @ Y.T          # r x B residual coordinates
    X = solve_lower_triangular(L, coords)  # r x B whitened signals

    out = np.zeros((B, f.shape[0]), dtype=float)
    # total energy
    total_energy = np.sum(X * X, axis=0)

    for j, freq in enumerate(f):
        phase = 2.0 * np.pi * freq * elapsed
        q_cos = Q.T @ np.cos(phase)
        q_sin = Q.T @ np.sin(phase)
        x_cos = solve_lower_triangular(L, q_cos[:, None])[:, 0]
        x_sin = solve_lower_triangular(L, q_sin[:, None])[:, 0]
        H = np.column_stack([x_cos, x_sin])
        sv = np.linalg.svd(H, compute_uv=False)
        sigma = sv
        keep = sigma > (1e-10 * sigma[0] if sigma[0] > 0 else 0.0)
        # If sigma[0]<=0, keep all? Better threshold = 1e-10*sigma[0]. If sigma[0]=0, threshold=0, keep sigma>0.
        keep = sigma > (1e-10 * sigma[0])
        U, Vh, sv = np.linalg.svd(H)
        Ukeep = U[:, keep]
        # proj
        if np.count_nonzero(keep) == 0:
            out[:, j] = 0.0
            continue
        proj_energy = np.sum((Ukeep.T @ X) ** 2, axis=0)
        out[:, j] = np.where(total_energy > 0.0, proj_energy / total_energy, 0.0)
    return out
(no output)
>>> def spectrum(t, Q, L, f, Y):
    t = np.asarray(t, dtype=float)
    Q = np.asarray(Q, dtype=float)
    L = np.asarray(L, dtype=float)
    f = np.asarray(f, dtype=float)
    Y = np.asarray(Y, dtype=float)
    r = Q.shape[1]
    B = Y.shape[0]
    elapsed = t - t[0]

    coords = Q.T @ Y.T
    X = solve_lower_triangular(L, coords)
    total_energy = np.sum(X * X, axis=0)

    out = np.zeros((B, f.shape[0]), dtype=float)
    for j, freq in enumerate(f):
        phase = 2.0 * np.pi * freq * elapsed
        q_cos = Q.T @ np.cos(phase)
        q_sin = Q.T @ np.sin(phase)
        x_cos = solve_lower_triangular(L, q_cos[:, None])[:, 0]
        x_sin = solve_lower_triangular(L, q_sin[:, None])[:, 0]
        H = np.column_stack([x_cos, x_sin])
        U, s, Vt = np.linalg.svd(H, full_matrices=False)
        keep = s > (1e-10 * s[0])
        # If all singular values zero, keep is all False
        Ukeep = U[:, keep]
        if keep.any():
            proj_energy = np.sum((Ukeep.T @ X) ** 2, axis=0)
            out[:, j] = np.where(total_energy > 0.0, proj_energy / total_energy, 0.0)
    return out
(no output)
>>> np.random.default_rng(0)
n,r,B = 20,5,3
Qn = np.random.randn(n,r)
Qn, R = np.linalg.qr(Qn)
Q = Qn[:, :r]
L = np.tril(np.random.randn(r,r)) + np.eye(r)
f = np.array([0.2, 0.5, 1.0])
t = np.linspace(0.3, 10, n)
Te = t - t[0]
# create signals as combos of harmonic + random residual
Y = np.zeros((B,n))
for idx in range(B):
    Y[idx] = np.sin(2*np.pi*0.4*Te + idx) + 0.1*np.random.randn(n)
out = spectrum(t,Q,L,f,Y)
print(out)
# direct ref per-signal
def solve_tri_direct(L, b): return np.linalg.solve(L, b)
coords = Q.T @ Y.T
for j,freq in enumerate(f):
    phase=2*np.pi*freq*Te
    xq = solve_tri_direct(L, Q.T @ np.cos(phase))
    xr = solve_tri_direct(L, Q.T @ np.sin(phase))
    H=np.column_stack([xq,xr])
    s=np.linalg.svd(H, compute_uv=False)
    keep=s>(1e-10*s[0])
    U,_,Vt=np.linalg.svd(H)
    Uk=U[:,keep]
    for i in range(B):
        x=solve_tri_direct(L, coords[:,i])
        proj=Uk@(Uk.T@x)
        print(freq, i, np.dot(proj,proj)/np.dot(x,x))
[[0.17883148 0.40092119 0.46879275]
 [0.63417764 0.52179326 0.01749622]
 [0.01299103 0.07969975 0.55478058]]

[stderr]
Traceback (most recent call last):
  File "/Users/bulat/Documents/inkling-code/repl_worker.py", line 44, in run
    exec(compile(tree, "<repl>", "exec"), G)
  File "<repl>", line 27, in <module>
IndexError: boolean index did not match indexed array along axis 1; size of axis is 5 but size of corresponding boolean axis is 2

[error raised]
>>> for j,freq in enumerate(f):
    phase=2*np.pi*freq*Te
    xq = np.linalg.solve(L, Q.T @ np.cos(phase))
    xr = np.linalg.solve(L, Q.T @ np.sin(phase))
    H=np.column_stack([xq,xr])
    s=np.linalg.svd(H, compute_uv=False)
    keep=s>(1e-10*s[0])
    U,s,Vt=np.linalg.svd(H, full_matrices=False)
    Uk=U[:,keep]
    for i in range(B):
        x=solve_tri_direct(L, coords[:,i])
        proj=Uk@(Uk.T@x) if Uk.shape[1] else np.zeros_like(x)
        print(freq, i, np.dot(proj,proj)/np.dot(x,x))
0.2 0 0.1788314803081255
0.2 1 0.6341776390040029
0.2 2 0.012991028812965504
0.5 0 0.40092119397985626
0.5 1 0.5217932556321799
0.5 2 0.07969974642261028
1.0 0 0.46879274939668064
1.0 1 0.017496216522424918
1.0 2 0.5547805808966098

>>> Yzero = np.zeros((2,n))
print(spectrum(t,Q,L,f,Yzero))
# rank zero: choose f very far? or constant signal => Q.T of constant may zero if constant orthogonal/residual null, need see
Yconst = np.ones((2,n))
print(spectrum(t,Q,L,f,Yconst))
# rank one: construct L/Q such that cos and sin transforms same? rank one pair occurs if sin transform is zero? e.g freq==0? f nonempty frequencies includes zero? cycles/day zero frequency, phase=0, cos=1, sin=0
print(spectrum(t,Q,L,[0.0],Y))
[[0. 0. 0.]
 [0. 0. 0.]]
[[0.53278528 0.91019692 0.17426624]
 [0.53278528 0.91019692 0.17426624]]
[[0.33038737]
 [0.06821952]
 [0.21814156]]

[stderr]
<repl>:29: RuntimeWarning: invalid value encountered in divide

>>> def spectrum(t, Q, L, f, Y):
    t = np.asarray(t, dtype=float)
    Q = np.asarray(Q, dtype=float)
    L = np.asarray(L, dtype=float)
    f = np.asarray(f, dtype=float).ravel()
    Y = np.asarray(Y, dtype=float)
    B = Y.shape[0]
    elapsed = t - t[0]
    coords = Q.T @ Y.T
    X = solve_lower_triangular(L, coords)
    total_energy = np.sum(X * X, axis=0)
    out = np.zeros((B, f.size), dtype=float)
    safe_total = np.where(total_energy > 0.0, total_energy, 1.0)
    for j, freq in enumerate(f):
        phase = 2.0 * np.pi * freq * elapsed
        x_cos = solve_lower_triangular(L, (Q.T @ np.cos(phase))[:, None])[:, 0]
        x_sin = solve_lower_triangular(L, (Q.T @ np.sin(phase))[:, None])[:, 0]
        H = np.column_stack([x_cos, x_sin])
        U, s, _ = np.linalg.svd(H, full_matrices=False)
        keep = s > (1e-10 * s[0])
        if not np.any(keep):
            continue
        Ukeep = U[:, keep]
        proj_energy = np.sum((Ukeep.T @ X) ** 2, axis=0)
        out[:, j] = np.where(total_energy > 0.0, proj_energy / safe_total, 0.0)
    return out

print(spectrum(t,Q,L,[0.0,0.2],Y))
[[0.33038737 0.17883148]
 [0.06821952 0.63417764]
 [0.21814156 0.01299103]]

>>> print(spectrum(t,Q,L,f,np.zeros((2,n))))
Yzero2 = np.random.randn(B,n)*0
print(spectrum(t,Q,L,[0.0,0.3],Yzero2))
[[0. 0. 0.]
 [0. 0. 0.]]
[[0. 0.]
 [0. 0.]
 [0. 0.]]

```
<!-- answer -->
import numpy as np


def spectrum(t, Q, L, f, Y):
    """Partial R2 of whitened residual signals for each harmonic pair.

    Transforms every signal/cosine/sine column by residual coordinates followed by
    a lower-triangular whitening solve. Each frequency projects the transformed
    signals onto sufficiently large left singular vectors of its harmonic pair.
    """
    t = np.asarray(t, dtype=float)
    Q = np.asarray(Q, dtype=float)
    L = np.asarray(L, dtype=float)
    f = np.asarray(f, dtype=float).ravel()
    Y = np.asarray(Y, dtype=float)

    B = Y.shape[0]
    r = Q.shape[1]
    elapsed = t - t[0]

    def solve_lower_triangular(C):
        # C has columns as RHS; forward substitution only, no explicit inverse.
        X = np.empty_like(C)
        for i in range(r):
            rhs = C[i, :].copy()
            if i:
                rhs = rhs - L[i, :i] @ X[:i, :]
            X[i, :] = rhs / L[i, i]
        return X

    X = solve_lower_triangular(Q.T @ Y.T)
    total_energy = np.sum(X * X, axis=0)
    safe_total = np.where(total_energy > 0.0, total_energy, 1.0)
    out = np.zeros((B, f.size), dtype=float)

    for j, freq in enumerate(f):
        phase = 2.0 * np.pi * freq * elapsed
        x_cos = solve_lower_triangular((Q.T @ np.cos(phase))[:, None])[:, 0]
        x_sin = solve_lower_triangular((Q.T @ np.sin(phase))[:, None])[:, 0]
        H = np.column_stack([x_cos, x_sin])

        U, s, _ = np.linalg.svd(H, full_matrices=False)
        keep = s > 1e-10 * s[0]
        if not np.any(keep):
            continue

        Ukeep = U[:, keep]
        proj_energy = np.sum((Ukeep.T @ X) ** 2, axis=0)
        out[:, j] = np.where(total_energy > 0.0, proj_energy / safe_total, 0.0)

    return out