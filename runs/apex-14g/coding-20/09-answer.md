<!-- profile=inkling-pi qid=9 wall=271.9s completion_tokens=12823 rounds=8 execs=7 mode=agentic repl=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T04:43:40 -->
<!-- tool transcript (not submitted) -->
```
>>> import numpy as np
print(np.expand_dims(np.array(1.0), axis=-1).shape)
print(np.broadcast_to(np.array(1.0), (2,3,1)).shape)

(1,)
(2, 3, 1)

>>> import numpy as np

def power(beta, G, rss):
    beta = np.asarray(beta, dtype=np.float64)
    G = np.asarray(G, dtype=np.float64)
    rss = np.asarray(rss, dtype=np.float64)
    k = beta.shape[-1] // 2
    leading = beta.shape[:-1]
    x = beta.reshape(leading + (k, 2))
    c = x[..., 0]
    s = x[..., 1]
    G11 = G[..., 0, 0]
    G12 = G[..., 0, 1]
    G21 = G[..., 1, 0]
    G22 = G[..., 1, 1]
    qf = c * c * G11 + c * s * (G12 + G21) + s * s * G22
    rss_view = np.broadcast_to(np.expand_dims(rss, axis=-1), leading + (1,))
    out = qf / rss_view
    return np.clip(out, 0.0, 1.0)

# test unbatched
beta = np.array([0.2, 0.3, -0.1, 0.05]) # k=2
G = np.array([[[1.0, 0.5], [0.5, 2.0]], [[0.5, 0.0], [0.0, 1.0]]])
rss = 0.7
print(power(beta,G,rss))
print(power(beta,G,np.array(0.7)))
print(power(beta,G,np.array([0.7])[()] if False else 0.7))

# test batched
beta_b = np.array([[0.2,0.3,-0.1,0.05],[0.9,0.2,0.3,-0.1]]) # shape (2,4), k=2
G_b = np.array([[[1.0,0.5],[0.5,2.0]], [[0.5,0.0],[0.0,1.0]]]) # (2,2,2)
rss_b = np.array([0.7, 0.2])
print(power(beta_b, G_b, rss_b))
print(power(beta_b, G_b, 0.7))

# noncontiguous slices
big = np.zeros((2,2,4))
big[..., ::2] = np.array([0.2,0.3,0.01,0.05]) # maybe shape?
print(big.shape)
print(power(big[0], G, np.array([0.7]).reshape(1)[0] if False else 0.7))

[0.4        0.01071429]
[0.4        0.01071429]
[0.4        0.01071429]
[[0.4        0.01071429]
 [1.         0.275     ]]
[[0.4        0.01071429]
 [1.         0.07857143]]

[stderr]
Traceback (most recent call last):
  File "/Users/bulat/Documents/inkling-code/repl_worker.py", line 37, in run
    exec(compile(ast.Module(body=head, type_ignores=[]),
  File "<repl>", line 38, in <module>
ValueError: could not broadcast input array from shape (4,) into shape (2,2,2)

[error raised]
>>> import numpy as np

def power(beta, G, rss):
    beta = np.asarray(beta, dtype=np.float64)
    G = np.asarray(G, dtype=np.float64)
    rss = np.asarray(rss, dtype=np.float64)
    k = beta.shape[-1] // 2
    leading = beta.shape[:-1]
    x = beta.reshape(leading + (k, 2))
    c = x[..., 0]
    s = x[..., 1]
    G11 = G[..., 0, 0]
    G12 = G[..., 0, 1]
    G21 = G[..., 1, 0]
    G22 = G[..., 1, 1]
    qf = c * c * G11 + c * s * (G12 + G21) + s * s * G22
    rss_view = np.broadcast_to(np.expand_dims(rss, axis=-1), leading + (1,))
    out = qf / rss_view
    return np.clip(out, 0.0, 1.0)

big_beta = np.random.default_rng(0).normal(size=(2,3,4)) # shape m,n,4, k=2
beta_view = big_beta[:, ::2, :] # shape (2,2,4) noncontiguous? likely
print(beta_view.shape, beta_view.flags.c_contiguous)
G = np.array([[[1.0, 0.5],[0.5, 2.0]], [[0.5,0.0],[0.0,1.0]]])
rss = np.array([0.7, 0.4, 1.1]).reshape(2,1).repeat(2,axis=1) # shape (2,2)? interesting exact leading (2,2)
print(rss.shape, beta_view.shape[:-1])
print(power(beta_view, G, rss).shape)
# custom leading = (m,n), rss exact same
rss_exact = np.array([[0.5,0.6],[0.7,0.8]])
print(power(beta_view, G, rss_exact).shape)
# noncontiguous G slice
G_full = np.random.default_rng(1).normal(size=(3,2,2,2)) # k? shape maybe (k,2,2)? no
print(G_full.shape)
# Try rss exact shape (2,2) vs scalar rss
print(power(beta_view, G, 0.8).shape)
# batched leading (2,2), unbatched G, unbatched beta shape (4,)
print(power(beta_view[0], G, 0.8).shape)
# 2D batch with batched G same leading
G_batched = np.random.default_rng(2).normal(size=(beta_view.shape[:-1] + (2,2,2)))
# make symmetric? formulas handle nonsymmetric
print(power(beta_view, G_batched, rss_exact).shape)

(2, 2, 4) False

[stderr]
Traceback (most recent call last):
  File "/Users/bulat/Documents/inkling-code/repl_worker.py", line 37, in run
    exec(compile(ast.Module(body=head, type_ignores=[]),
  File "<repl>", line 25, in <module>
ValueError: cannot reshape array of size 3 into shape (2,1)

[error raised]
>>> print("ok")

ok

>>> # rerun same setup
print(beta_view.shape, beta_view.flags.c_contiguous)
rss_exact = np.array([[0.5,0.6],[0.7,0.8]])
print(power(beta_view, G, rss_exact).shape)
print(power(beta_view, G, 0.8).shape)
print(power(beta_view[0], G, 0.8).shape)
G_batched = np.random.default_rng(2).normal(size=(beta_view.shape[:-1] + (2,2,2)))
print(power(beta_view, G_batched, rss_exact).shape)
# unbatched k=1 beta view from noncontig
print(power(beta_view[:,0,:], G[0:1], np.array([0.5,0.7])).shape)
print(power(beta_view[:,0,:], G[0:1], 0.9).shape)

(2, 2, 4) False
(2, 2, 2)
(2, 2, 2)
(2, 2)
(2, 2, 2)
(2, 2)
(2, 2)

>>> def direct_power(beta, G, rss):
    beta = np.asarray(beta, dtype=np.float64)
    G = np.asarray(G, dtype=np.float64)
    k = beta.shape[-1]//2
    leading = beta.shape[:-1]
    bins = beta.reshape(leading + (k,2))
    out = np.empty(leading + (k,), dtype=np.float64)
    for r in range(np.prod(leading) if np.prod(leading) else 1):
        pass
    return out
# no loops output via einsum instead
print(np.einsum('...i,...j,...ij->...', np.array([[1,2],[3,4]]), [0.2,0.3], [[1.0,0.5],[0.5,2.0]]) if False else "skip")

skip

>>> def brute(beta,G,rss):
    beta=np.asarray(beta,dtype=np.float64)
    G=np.asarray(G,dtype=np.float64)
    rss=np.asarray(rss,dtype=np.float64)
    k=beta.shape[-1]//2
    leading=beta.shape[:-1]
    out=np.empty(leading + (k,), dtype=np.float64)
    x=beta.reshape(leading + (k,2))
    for idx in np.ndindex(leading):
        for j in range(k):
            c=x[idx + (j,0)]
            s=x[idx + (j,1)]
            out[idx + (j,)] = c*c*G[idx + (j,0,0)] + c*s*(G[idx + (j,0,1)] + G[idx + (j,1,0)]) + s*s*G[idx + (j,1,1)]
    out = out / rss[idx[:0] if False else None] if False else out
    # divide by rss
    rssv = np.broadcast_to(np.expand_dims(rss, axis=-1), leading + (1,))
    return np.clip(out/rssv,0,1)

for trial in range(5):
    shape=(2,3) if trial%2==0 else ()
    beta=np.random.normal(size=shape + (2*(2+trial),))
    G=np.random.normal(size=shape + (2+trial,2,2)) if trial%2==0 else np.random.normal(size=(2+trial,2,2))
    # make G not necessarily symmetric to test full formula
    rss=np.random.uniform(0.1,2,size=shape) if shape else np.float64(1.0)
    got=power(beta,G,rss)
    want=brute(beta,G,rss)
    print(trial, got.shape, np.allclose(got, want), np.max(abs(got-want)))

0 (2, 3, 2) True 0.0
1 (3,) True 0.0
2 (2, 3, 4) True 0.0
3 (5,) True 0.0
4 (2, 3, 6) True 0.0

```
<!-- answer -->
import numpy as np

def power(beta, G, rss):
    beta = np.asarray(beta, dtype=np.float64)
    G = np.asarray(G, dtype=np.float64)
    rss = np.asarray(rss, dtype=np.float64)
    k = beta.shape[-1] // 2
    leading = beta.shape[:-1]
    pair = beta.reshape(leading + (k, 2))
    c = pair[..., 0]
    s = pair[..., 1]
    G11 = G[..., 0, 0]
    G12 = G[..., 0, 1]
    G21 = G[..., 1, 0]
    G22 = G[..., 1, 1]
    qf = c * c * G11 + c * s * (G12 + G21) + s * s * G22
    rss_view = np.broadcast_to(np.expand_dims(rss, axis=-1), leading + (1,))
    return np.clip(qf / rss_view, 0.0, 1.0)
