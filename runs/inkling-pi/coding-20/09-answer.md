<!-- profile=inkling-pi qid=9 wall=68.4s completion_tokens=3535 reasoning_tokens=3231 finish=stop max_tokens=16384 temperature=1.0 ts=2026-12-14T03:16:18 -->
<!-- reasoning trace (not submitted) -->
We need answer coding task. Need provide complete function with imports or headers. Need analyze problem carefully.

We need implement power(beta,G,rss). Inputs:
- Float beta shape (...,2*k), alternating cosine and sine coefficients. So for each index in leading shape, beta has 2k entries: probably [c_1,s_1,c_2,s_2,...,c_k,s_k] alternating cosine and sine coefficients.
- G contains k symmetric 2 by 2 Gram matrices. Shape? likely (k,2,2) or (...,k,2,2)? "G contains k symmetric 2 by 2 Gram matrices". Could be (k,2,2).
- Positive rss scalar or has exactly leading shape of beta. So rss shape () or (...,) i.e. same leading shape as beta.

Return each pair's quadratic form divided by its own replicate's rss, clipped to [0,1], shape (...,k).

Each pair (cos coeff, sine coeff) with Gram matrix G[j] (2x2): quadratic form = [c,s]^T G[j] [c,s] = c^T G c. Divide by rss, clip to [0,1].

Need support unbatched vectors and positive batch dimensions and noncontiguous inputs. No Python loops. Use numpy. "positive batch dimensions" means beta can be 1-D? unbatched vectors shape (2k,)? Return shape (k,)? Batch dimensions positive means for beta shape (...,2k) with ... maybe arbitrary including zero. "Support unbatched vectors and positive batch dimensions" likely means beta shape (2k,) (unbatched) and (batch...,2k). Return shape (k,) for unbatched, (...,k) for batched.

RSS scalar or exactly leading shape.

Clip [0,1]: np.maximum(np.minimum(q/rss,1.0),0.0).

No Python loops: use numpy vectorized ops without for loops. We can use np.einsum with axes. Need preserve inputs: no mutating inputs; use np.asarray? copy? Avoid modifying. We can compute on views.

Need double precision. Ensure beta cast? Inputs float maybe not double. Use np.asarray(beta,dtype=np.float64) — this copies? np.asarray with dtype conversion may copy only if needed; conversion from float32 to float64 copies. That's fine, doesn't mutate input.

Need handle noncontiguous. Fine.

Implementation:
```
import numpy as np

def power(beta, G, rss):
    beta = np.asarray(beta, dtype=np.float64)
    G = np.asarray(G, dtype=np.float64)
    rss_in = np.asarray(rss, dtype=np.float64)
    # split alternating cos/sin
    # leading shape... reshape (..., k, 2)
    *lead, m = beta.shape
    k = m // 2
    b = beta.reshape(lead + (k,2))  # but if lead is empty tuple okay
```
Careful: beta.shape may be (2k,) only; *lead,m works: lead=(), m=2k. lead+(k,2) okay. If beta shape (...,2k). Good. Note reshape on noncontiguous array may copy — fine.

G shape (k,2,2). Could also be broadcastable? Spec says G contains k symmetric 2x2 matrices. likely shape (k,2,2). But could be (...,k,2,2)? "G contains k symmetric 2 by 2 Gram matrices" singular generic. Could rss have exactly leading shape. G likely (k,2,2) fixed. We'll accept shape (k,2,2); perhaps support leading? Keep simple.

Quadratic form per pair: For b (...,k,2), G (k,2,2): q_j = sum_{a,b} b[...,j,a] G[j,a,b] b[...,j,b]. Use einsum: `np.einsum('...ja,javan? ...')`. Better: q = np.einsum('...ja,...? ', ...). Define Gv = np.einsum('jab,...b->...ja', G, b) then q = np.einsum('...ja,...ja->...j', b, Gv). Or use `np.einsum('...j,j,...j->...j', b, G, b)`? Multidim einsum with ellipsis supported in numpy: `np.einsum('...i,ij,...j->...', b_flat, G, b_flat)` where b_flat shape (..., k, 2)? Need ellipsis ellipsis must be single. Shape (..., k, 2): axes '...ia'? Getting messy. Let's do manual:

`b_i = b[..., 0]`, b_j = b[...,1]`; G[:, 0,0] shape (k,), etc. q = b0[...,None?]`... Need preserve leading shape (...,k).

Use broadcasting:
```
c = b[...,0]  # (..., k)
s = b[...,1]
G11 = G[:,0,0]; G12 = G[:,0,1]; G22 = G[:,1,1]
q = c*c*G11 + (c*s*G12[...,?]) ...
```
But c*s*(G12+G21). G symmetric: q = c^2*G00 + 2*c*s*G01 + s^2*G11. q = c*c*G[:,0,0] + 2*c*s*G[:,0,1] + s*s*G[:,1,1]. Here c shape (...,k), G[:,0,0] shape (k,) broadcasts against trailing dim k. Good. This is vectorized, no loops. Symmetric assumption.

But perhaps want exact quadratic form using both off-diagonals without assuming symmetry? G given symmetric. Could use q = c*c*G[:,0,0] + c*s*(G[:,0,1]+G[:,1,0]) + s*s*G[:,1,1]. That's robust. Good.

rss: scalar or shape (...,). Need divide: q has leading shape (...,k). rss shape (...,) or (). For scalar, q/rss. For (...,): rss[...,None] broadcasting across last axis k? Need align: rss shape (...,) vs q shape (...,k). If rss shape e.g. (batch1,batch2), q shape (batch1,batch2,k). rss[...,None] shape (b1,b2,1) broadcasts. But `.shape[...]`—if lead empty (unbatched beta (2k,)), rss scalar only? Spec: "positive rss is scalar or has exactly the leading shape of beta." Leading shape of unbatched beta is () (empty). scalar. So fine.

But careful: `beta` 1-D of length 2k, lead=(), rss must be scalar. We can just divide.

RSS validation: positive. "Inputs are valid as specified" so no need validate. Could optionally np.asarray(rss). We should not copy unnecessarily? Fine.

Need output shape (...,k) and for unbatched beta return shape (k,). q shape (k,) from c (k,). Good.

Return clipped.

Now "Preserve inputs": don't modify. np.asarray and reshape copies are okay. Need perhaps not mutate beta. Fine.

"Explain any requested complexity or numerical guarantee in at most three sentences." So final answer should include code plus maybe explanation in ≤3 sentences. We need produce complete function with imports. The user asked to implement. We'll answer with code block plus 3 sentences max? They say "Explain any requested complexity or numerical guarantee in at most three sentences." There is no explicit request. We can include short note.

Also mention "no Python loops" satisfied—vectorized NumPy einsum/broadcast.

Potential nuance: G could be shape (...,k,2,2)? "G contains k symmetric 2 by 2 Gram matrices." I'd treat G shape (k,2,2). Could also allow (k,2,2) only. But maybe to "Support ... noncontiguous inputs". Our indexing G[:,0,0] handles noncontiguous.

Need think about "alternating cosine and sine coefficients": beta[...,2j] = cosine, beta[...,2j+1] = sine. Yes.

Now, should we make sure output dtype float. Yes.

RSS: possibly scalar 0-d; `np.asarray(rss, dtype=np.float64)`. If rss shape (...,) exact leading. We can do `r = np.broadcast_to?` Better not. Compute `q / rss` using broadcasting: q shape (b1,b2,k) / rss shape (b1,b2) — broadcasting rules align trailing dims: rss (b1,b2) vs q (b1,b2,k): aligns last dim b2 vs k -> error unless b2==k! So need `rss[..., None]`. For scalar, `rss[...,None]` fails. So:

```
r = np.asarray(rss,dtype=np.float64)
if r.ndim == 0:
    q = q / r
else:
    q = q / r[..., None]
```
This if is a Python branch but not a loop; fine. Or use `.reshape(*r.shape[:-1]?)`. Simpler: `r = r.reshape(r.shape + (1,)) if r.shape else r`. Hmm.

Use `np.expand_dims`? `np.expand_dims(r, axis=-1)` fails for 0-d? For 0-d, expand_dims gives shape (1,)? Actually np.expand_dims(np.float64(1.0), axis=-1) returns shape (1,)? Let's check: np.expand_dims of 0-d with axis=-1 gives shape (1,). Then q (k,)/ (1,) broadcasts fine gives (k,)? (k,) / (1,) -> (k,). Yes fine. Then for batched: shape (...,1) broadcasts. Good. But for unbatched beta with scalar rss: q shape (k,), rss reshape (1,) -> (k,) good. For scalar rss and unbatched beta: q shape (k,), r (1,) broadcasts. Good. But wait r shape (b1,b2) => r[...,None]. Use general: `r = np.asarray(rss, dtype=np.float64); r = r[..., None]` works for 0-d? `np.asarray(1.0)[..., None]` — indexing with None on 0-d yields shape (1,)? Yes, newaxis works on 0-D arrays. So `r = r[..., None]` universal. But careful: r shape (b1,b2) -> r[...,None] shape (b1,b2,1) good. q (b1,b2,k) / that good. For unbatched beta lead empty, r scalar -> shape (1,), q (k,) broadcast -> (k,). Good.

Clip: `np.clip(q,0.0,1.0)`.

One more consideration: dtype float input may include Python ints etc. np.asarray with dtype float64. Base R? The prompt says "Use Python 3 with NumPy, base R, C11 or Go standard library as indicated." The function spec likely expects Python with NumPy. We'll give Python.

"positive batch dimensions" maybe means batch dims are positive (nonzero) — no issue.

"alternating cosine and sine coefficients" maybe k = number of matrices. Use m//2. Validate not necessary.

Need maybe preserve inputs means do not write into G/beta. Our code avoids mutation.

Complexity: O(leading size * k) time, O(1) extra besides output. Could state 2 sentences.

Let's craft final answer with code and brief explanation.

Potential issue: np.asarray on noncontiguous; we don't modify. Reshape between dims on noncontiguous may copy—okay.

Alternative: use einsum for quadratic form. We could use `q = np.einsum('...j,j,...j->...j', b_flat, G, b_flat)`? Need dims: b_flat (..., k,2), axes '...j,j: ' no. Simpler broadcasting manual as above.

Let's double-check broadcasting shapes: b (...,k,2); c = b[...,0] shape (...,k); G11 shape (k,); c*c shape (...,k) * (k,) broadcasts along last axis (k) — yes works. q shape (...,k). Good.

Now final response: brief description + code + 1-3 sentences explanation. Ensure ≤3 sentences for complexity/numerical guarantee. We'll do two sentences.
<!-- answer -->
```python
import numpy as np

def power(beta, G, rss):
    beta = np.asarray(beta, dtype=np.float64)
    G = np.asarray(G, dtype=np.float64)
    *lead, m = beta.shape
    k = m // 2
    b = beta.reshape(lead + (k, 2))
    c = b[..., 0]
    s = b[..., 1]
    q = (c * c * G[:, 0, 0]
         + c * s * (G[:, 0, 1] + G[:, 1, 0])
         + s * s * G[:, 1, 1])
    r = np.asarray(rss, dtype=np.float64)
    q = q / r[..., None]
    return np.clip(q, 0.0, 1.0)
```

The computation is a single broadcasted NumPy expression over the leading shape, so it is O(size(leading)·k) time with array-shape-sized output and no Python loops. Double precision is used throughout; inputs are only read, never modified, and the result is clipped exactly to [0, 1].