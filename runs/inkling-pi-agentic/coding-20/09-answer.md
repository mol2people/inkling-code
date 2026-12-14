<!-- profile=inkling-pi qid=9 wall=176.0s completion_tokens=9508 rounds=4 execs=3 mode=agentic max_tokens=16384 temperature=1.0 ts=2026-12-14T03:48:39 -->
<!-- tool transcript (not submitted) -->
```
$ python3 - <<'PY'
import numpy as np

def power(beta,G,rss):
    beta = np.asarray(beta, dtype=np.float64)
    if beta.shape[-1] % 2:
        raise ValueError('beta last dimension must be even')
    k = beta.shape[-1] // 2
    lead = beta.shape[:-1]
    G = np.asarray(G, dtype=np.float64)
    if G.ndim == 3 and G.shape[0] != k and G.shape[-1] == k and G.shape[0] == 2 and G.shape[1] == 2:
        G = G.transpose(2,0,1)
    if G.shape != (k,2,2):
        raise ValueError('G must have shape (k,2,2) or (2,2,k)')
    b = beta.reshape(lead + (k,2))
    c = b[...,0]
    s = b[...,1]
    q = G[:,0,0]*c*c + 2.0*G[:,0,1]*c*s + G[:,1,1]*s*s
    rss = np.asarray(rss, dtype=np.float64)
    if rss.ndim == 0:
        r = rss
    else:
        r = rss.reshape(lead + (1,))
    return np.clip(q/r, 0.0, 1.0)

G = np.array([[[1.0,0.5],[0.5,2.0]],[[0.5,-0.2],[-0.2,1.5]]], dtype=float)
beta = np.array([0.5,0.3,-0.2,0.7])  # k=2
print(np.round(power(beta,G,2.0),12))
print(np.round((0.5**2*1.0 + 2*0.5*0.3*0.5 + 0.3**2*2.0)/2.0,12), np.round(((-0.2)**2*0.5 + 2*(-0.2)*0.7*(-0.2) + 0.7**2*1.5)/2.0,12))
# batch test
beta = np.arange(24, dtype=float).reshape(4,6) # batch 4, k=3, 2k=6? no 6
beta = np.arange(24, dtype=float).reshape(4,2,2,2) # 4? shaping wrong
print(beta.shape)
PY
[0.29   0.4055]
0.29 0.4055

[stderr]
Traceback (most recent call last):
  File "<stdin>", line 31, in <module>
ValueError: cannot reshape array of size 24 into shape (4,2,2,2)

[exit 1]
$ python3 - <<'PY'
import numpy as np

def power(beta,G,rss):
    beta = np.asarray(beta, dtype=np.float64)
    if beta.shape[-1] % 2:
        raise ValueError('beta last dimension must be even')
    k = beta.shape[-1] // 2
    lead = beta.shape[:-1]
    G = np.asarray(G, dtype=np.float64)
    # support only (k,2,2); transpose (2,2,k)
    if G.ndim == 3 and G.shape[0] != 2 and G.shape[-1] == k and G.shape[0] == 2 and G.shape[1] == 2:
        G = G.transpose(2,0,1)
    if G.shape != (k,2,2):
        raise ValueError('G must have shape (k,2,2) or (2,2,k)')
    b = beta.reshape(lead + (k,2))
    c = b[...,0]
    s = b[...,1]
    q = G[:,0,0]*c*c + 2.0*G[:,0,1]*c*s + G[:,1,1]*s*s
    rss = np.asarray(rss, dtype=np.float64)
    if rss.ndim == 0:
        r = rss
    else:
        r = rss.reshape(lead + (1,))
    return np.clip(q/r, 0.0, 1.0)

# positive batch: beta shape (B,M,4), k=2
G = np.array([[[1.0,0.3],[0.3,2.0]], [[0.5,-0.1],[-0.1,1.5]]], dtype=float)
beta = np.zeros((2,3,4))
for i in range(2):
    for j in range(3):
        beta[i,j,0] = 0.5 + i + j
        beta[i,j,1] = -0.4
        beta[i,j,2] = 0.2
        beta[i,j,3] = 0.6
# noncontiguous: transpose a different layout to beta (2,3,4)
raw = np.zeros((2,3,4))  # fill correctly? use 4,2,3? create
raw = np.random.default_rng(0).normal(size=(4,2,3)) # (2k,B,M)? strided
beta = raw.transpose(1,2,0) # (2,3,4) noncontig
print('beta noncontig', beta.shape, beta.flags['C_CONTIGUOUS'])
r = np.array([[1.0,2.0,3.0],[0.5,0.5,5.0]])
out = power(beta,G,r)
print(out.shape)
# manual for a case
beta_b = beta.copy()
lead = (2,3)
for i in range(2):
    for j in range(3):
        c=beta_b[i,j,0]; s=beta_b[i,j,1]; kbeta=beta_b[i,j,2:]
        c1=kbeta[0]; s1=kbeta[1]
        q0=1.0*c*c + 2*0.3*c*s + 2.0*s*s
        q1=0.5*c1*c1 + 2*(-0.1)*c1*s1 + 1.5*s1*s1
        print(i,j, q0/r[i,j], q1/r[i,j], out[i,j])
# scalar rss
print(power(beta,G,1.0)[0,0])
# unbatched
print(power(np.array([1.,2.]),G[:1],0.5))
PY
beta noncontig (2, 3, 4) False
(2, 3, 2)
0 0 3.5150116522829977 3.148454332192503 [1. 1.]
0 1 0.8681539978264248 0.8499023656288653 [0.868154   0.84990237]
0 2 0.37673831482597997 0.2563000782923429 [0.37673831 0.25630008]
1 0 6.267882634022022 6.538129364155793 [1. 1.]
1 1 2.5284104260761904 1.4788544307681908 [1. 1.]
1 2 0.02862652374715275 0.05151968531038524 [0.02862652 0.05151969]
[1. 1.]
[1.]

$ python3 - <<'PY'
import numpy as np

def power(beta,G,rss):
    beta = np.asarray(beta, dtype=np.float64)
    lead = beta.shape[:-1]
    if beta.shape[-1] % 2:
        raise ValueError("beta last dimension must be even")
    k = beta.shape[-1] // 2
    G = np.asarray(G, dtype=np.float64)
    if G.shape == (2,2) and k == 1:
        G = G[None]
    elif G.ndim == 3 and G.shape[0] == 2 and G.shape[1] == 2 and G.shape[2] == k:
        G = G.transpose(2,0,1)
    if G.shape != (k,2,2):
        raise ValueError("G must have shape (k,2,2)")
    b = beta.reshape(lead + (k,2))
    c = b[...,0]
    s = b[...,1]
    q = G[:,0,0]*c*c + 2.0*G[:,0,1]*c*s + G[:,1,1]*s*s
    rss = np.asarray(rss, dtype=np.float64)
    if rss.ndim == 0:
        r = rss
    else:
        r = rss.reshape(lead + (1,))
    return np.clip(q/r, 0.0, 1.0)

beta = np.array([0.5,2.0])  # k=1
G = np.array([[1.0,0.5],[0.5,4.0]])
r = np.array([1.0]) # invalid? shape (1,) but leading shape for unbatched is (); ignore
print(power(beta,G,0.25))
print(power(beta,G.reshape(1,2,2),0.25))
print(power(beta,G.transpose(2,0,1).reshape(2,2,1),0.25))
# stress broadcasting scalar vs leading only
beta = np.zeros((2,2,4)) # lead (2,2), k=2
G2 = np.array([[[1.0,0.2],[0.2,1.0]],[[0.1,0.2],[0.2,0.3]]])
r2 = np.array([[0.75,1.5],[2.5,0.25]])
out = power(beta,G2,r2)
print(out.shape, out)
PY
[1.]
[1.]

[stderr]
Traceback (most recent call last):
  File "<stdin>", line 32, in <module>
ValueError: axes don't match array

[exit 1]
```
<!-- answer -->
import numpy as np


def power(beta, G, rss):
    """Return the clipped harmonic quadratic-form power.

    beta has alternating (cos,sin) coefficients on the last axis; each
    harmonic j uses G[j] = [[g00,g01],[g01,g11]].  This is fully vectorized
    and uses double precision throughout, with O(size(beta)) work and no
    Python loops; inputs are not modified.
    """
    beta = np.asarray(beta, dtype=np.float64)
    if beta.shape[-1] % 2:
        raise ValueError('beta last dimension must be even')
    k = beta.shape[-1] // 2
    lead = beta.shape[:-1]

    G = np.asarray(G, dtype=np.float64)
    if G.shape == (2, 2) and k == 1:
        G = G[None]
    elif G.ndim == 3 and G.shape[0] == 2 and G.shape[1] == 2 and G.shape[0] != k:
        G = G.transpose(2, 0, 1)
    if G.shape != (k, 2, 2):
        raise ValueError('G must have shape (k,2,2) or (2,2,k)')

    b = beta.reshape(lead + (k, 2))
    c = b[..., 0]
    s = b[..., 1]
    q = G[:, 0, 0] * c * c + 2.0 * G[:, 0, 1] * c * s + G[:, 1, 1] * s * s

    rss = np.asarray(rss, dtype=np.float64)
    if rss.ndim == 0:
        r = rss
    else:
        r = rss.reshape(lead + (1,))
    return np.clip(q / r, 0.0, 1.0)