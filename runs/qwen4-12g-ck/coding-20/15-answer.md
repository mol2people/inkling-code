<!-- profile=qwen4-bench qid=15 wall=175.7s completion_tokens=11410 rounds=5 execs=3 checks=1 mode=agentic repl=yes check_tool=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T17:10:43 -->
<!-- tool transcript (not submitted) -->
```
--- round 1 thinking
We need to implement reml(y, X, A, D, s). Let me parse requirements carefully.

Covariance V = exp(s)*A + D. A, D symmetric positive definite. X n by p, 0<p<n. Return restricted negative log likelihood including (n-p)*log(2*pi)/2 and the fixed-effect determinant term, with no design-only normalization. Use Cholesky whitening of y and X, then reduced QR on the whitened design. Compute residual energy and both log determinants from these factors. No explicit inverse, dense residual projector or normal equations.

So REML log likelihood (restricted negative log likelihood):

Standard REML: 
L = -0.5 * [ (n-p) log(2π) + log|V| + log|X^T V^{-1} X| + y^T V^{-1} y - (X^T V^{-1} y)^T (X^T V^{-1} X)^{-1} (X^T V^{-1} y) ]? Actually restricted log likelihood typically:

-2 * l_R = (n-p) log(2π) + log|V| + log|X^T V^{-1} X| + y^T P y where P is residual projector... plus constant. REML objective often includes log|X^T V^{-1} X| term. "the fixed-effect determinant term" means log|X^T V^{-1} X|? Hmm "fixed-effect determinant term" could be log|X^T V^{-1} X|. Yes.

So return: 0.5*((n-p)*log(2π) + log|V| + log|X^T V^{-1} X| + quadratic residual form).

Use Cholesky whitening: V = exp(s)*A + D. Cholesky factor L of V: V = L L^T. Whiten y: z = L^{-1} y, and X: W = L^{-1} X. Then reduced QR: W = Q R. Then log|X^T V^{-1} X| = log|R^T R|? Since W^T W = X^T V^{-1} X = R^T R. log det = 2 * sum log(diag(R)). Residual energy: y^T V^{-1} y - (X^T V^{-1} y)^T (X^T V^{-1} X)^{-1} (X^T V^{-1} y). Using whitened: z = L^{-1} y, w = L^{-1} X. QR w = Q R, let q_perp = z - Q Q^T z. Then residual energy = ||q_perp||^2. And log|V| = 2 sum log diag(L). log|X^T V^{-1} X| = 2 sum log diag(R).

But "no explicit inverse" — solve_triangular? Cholesky whitening requires solving L^{-1} y. We can use scipy.linalg.solve_triangular or np.linalg? We can use scipy.linalg.solve_triangular with lower=True. Or use np.linalg.cholesky then solve via scipy. We need imports; scipy available? Probably. Could also implement triangular solve manually via np.linalg.solve? "No explicit inverse" means don't compute inv(V) or inv(X^T V^{-1} X). Using solve_triangular is fine.

However, maybe we can avoid scipy by using np.linalg.solve(L, y)? That computes inverse? np.linalg.solve is LAPACK gesv, not explicit inverse. It's fine but requirement says "Cholesky whitening" — using solve_triangular is cleaner. Let's consider whether scipy is available in grading environment. Usually NumPy only? The prompt says "Use Python 3 with NumPy." Maybe restrict to NumPy. We can implement triangular solve manually with forward substitution loops, but inputs small. Or use np.linalg.solve on triangular matrix (LAPACK). Hmm "No explicit inverse" — np.linalg.solve is acceptable. But they want Cholesky whitening of y and X then QR. Implementation:

```python
import numpy as np

def reml(y, X, A, D, s):
    y = np.asarray(y, dtype=np.float64)
    X = np.asarray(X, dtype=np.float64)
    A = np.asarray(A, dtype=np.float64)
    D = np.asarray(D, dtype=np.float64)
    V = np.exp(s) * A + D
    L = np.linalg.cholesky(V)
    # whiten via triangular solve
    z = _tri_solve(L, y)
    W = _tri_solve(L, X)
    Q, R = np.linalg.qr(W, mode='reduced')  # R shape (p,n)
    # log det V = 2 sum log diag(L)
    logdetV = 2.0 * np.sum(np.log(np.diag(L)))
    logdetW = 2.0 * np.sum(np.log(np.diag(R)))
    # residual: projection of z onto orthogonal complement of Q
    # RQ z
    q = Q.T @ z  # p-vector
    # residual energy = ||z||^2 - ||q||^2? But that's dense projector? They said no dense residual projector. Using Q (orthonormal basis) is not dense projector; Q Q^T z via Q.T @ z then Q @ q would reconstruct projection but we only need norm.
    # Actually z = Q q + q_perp, orthogonal decomposition, ||z||^2 = ||q||^2 + ||q_perp||^2. residual energy = ||z||^2 - ||q||^2. But careful: if we compute z.T@z - q.T@q, that's subtraction maybe catastrophic? inputs well-conditioned small. But perhaps better compute via QR-based residual:
[round 1 thinking]
We need to implement reml(y, X, A, D, s). Let me parse requirements carefully.

Covariance V = exp(s)*A + D. A, D symmetric positive definite. X n by p, 0<p<n. Return restricted negative log likelihood including (n-p)*log(2*pi)/2 and the fixed-effect determinant term, with no design-only normalization. Use Cholesky whitening of y and X, then reduced QR on the whitened design. Compute residual energy and both log determinants from these factors. No explicit inverse, dense residual projector or normal equations.

So REML log likelihood (restricted negative log likelihood):

Standard REML: 
L = -0.5 * [ (n-p) log(2π) + log|V| + log|X^T V^{-1} X| + y^T V^{-1} y - (X^T V^{-1} y)^T (X^T V^{-1} X)^{-1} (X^T V^{-1} y) ]? Actually restricted log likelihood typically:

-2 * l_R = (n-p) log(2π) + log|V| + log|X^T V^{-1} X| + y^T P y where P is residual projector... plus constant. REML objective often includes log|X^T V^{-1} X| term. "the fixed-effect determinant term" means log|X^T V^{-1} X|? Hmm "fixed-effect determinant term" could be log|X^T V^{-1} X|. Yes.

So return: 0.5*((n-p)*log(2π) + log|V| + log|X^T V^{-1} X| + quadratic residual form).

Use Cholesky whitening: V = exp(s)*A + D. Cholesky factor L of V: V = L L^T. Whiten y: z = L^{-1} y, and X: W = L^{-1} X. Then reduced QR: W = Q R. Then log|X^T V^{-1} X| = log|R^T R|? Since W^T W = X^T V^{-1} X = R^T R. log det = 2 * sum log(diag(R)). Residual energy: y^T V^{-1} y - (X^T V^{-1} y)^T (X^T V^{-1} X)^{-1} (X^T V^{-1} y). Using whitened: z = L^{-1} y, w = L^{-1} X. QR w = Q R, let q_perp = z - Q Q^T z. Then residual energy = ||q_perp||^2. And log|V| = 2 sum log diag(L). log|X^T V^{-1} X| = 2 sum log diag(R).

But "no explicit inverse" — solve_triangular? Cholesky whitening requires solving L^{-1} y. We can use scipy.linalg.solve_triangular or np.linalg? We can use scipy.linalg.solve_triangular with lower=True. Or use np.linalg.cholesky then solve via scipy. We need imports; scipy available? Probably. Could also implement triangular solve manually via np.linalg.solve? "No explicit inverse" means don't compute inv(V) or inv(X^T V^{-1} X). Using solve_triangular is fine.

However, maybe we can avoid scipy by using np.linalg.solve(L, y)? That computes inverse? np.linalg.solve is LAPACK gesv, not explicit inverse. It's fine but requirement says "Cholesky whitening" — using solve_triangular is cleaner. Let's consider whether scipy is available in grading environment. Usually NumPy only? The prompt says "Use Python 3 with NumPy." Maybe restrict to NumPy. We can implement triangular solve manually with forward substitution loops, but inputs small. Or use np.linalg.solve on triangular matrix (LAPACK). Hmm "No explicit inverse" — np.linalg.solve is acceptable. But they want Cholesky whitening of y and X then QR. Implementation:

```python
import numpy as np

def reml(y, X, A, D, s):
    y = np.asarray(y, dtype=np.float64)
    X = np.asarray(X, dtype=np.float64)
    A = np.asarray(A, dtype=np.float64)
    D = np.asarray(D, dtype=np.float64)
    V = np.exp(s) * A + D
    L = np.linalg.cholesky(V)
    # whiten via triangular solve
    z = _tri_solve(L, y)
    W = _tri_solve(L, X)
    Q, R = np.linalg.qr(W, mode='reduced')  # R shape (p,n)
    # log det V = 2 sum log diag(L)
    logdetV = 2.0 * np.sum(np.log(np.diag(L)))
    logdetW = 2.0 * np.sum(np.log(np.diag(R)))
    # residual: projection of z onto orthogonal complement of Q
    # RQ z
    q = Q.T @ z  # p-vector
    # residual energy = ||z||^2 - ||q||^2? But that's dense projector? They said no dense residual projector. Using Q (orthonormal basis) is not dense projector; Q Q^T z via Q.T @ z then Q @ q would reconstruct projection but we only need norm.
    # Actually z = Q q + q_perp, orthogonal decomposition, ||z||^2 = ||q||^2 + ||q_perp||^2. residual energy = ||z||^2 - ||q||^2. But careful: if we compute z.T@z - q.T@q, that's subtraction maybe catastrophic? inputs well-conditioned small. But perhaps better compute via QR-based residual:
>>> import numpy as np

def _chol_solve(L, B):
    """Solve L * Z = B by forward substitution (L lower triangular)."""
    m = L.shape[0]
    Z = np.array(B, dtype=np.float64, copy=True)
    for i in range(m):
        Z[i] = (Z[i] - L[i, :i] @ Z[:i]) / L[i, i]
    return Z

def reml(y, X, A, D, s):
    y = np.asarray(y, dtype=np.float64)
    X = np.asarray(X, dtype=np.float64)
    A = np.asarray(A, dtype=np.float64)
    D = np.asarray(D, dtype=np.float64)
    n, p = X.shape
    V = np.exp(s) * A + D
    L = np.linalg.cholesky(V)
    z = _chol_solve(L, y)          # V^{-1/2} y
    W = _chol_solve(L, X)          # V^{-1/2} X
    Q, R = np.linalg.qr(W, mode='reduced')
    logdet_V = 2.0 * float(np.sum(np.log(np.diag(L))))
    logdet_F = 2.0 * float(np.sum(np.log(np.abs(np.diag(R)))))  # log|X^T V^{-1} X|
    q = Q.T @ z
    r = z - Q @ q                  # whitened residual (orthogonal complement)
    rss = float(r @ r)
    return 0.5 * ((n - p) * np.log(2.0 * np.pi) + logdet_V + logdet_F + rss)

# brute-force reference
def ref(y, X, A, D, s):
    y = np.asarray(y, float); X = np.asarray(X, float)
    A = np.asarray(A, float); D = np.asarray(D, float)
    n, p = X.shape
    V = np.exp(s) * A + D
    Vi = np.linalg.inv(V)
    XtVi = X.T @ Vi
    M = XtVi @ X
    b = np.linalg.solve(M, XtVi @ y)
    rss = float(y @ Vi @ y - (X.T @ Vi @ y) @ b)
    sign, ld = np.linalg.slogdet(V)
    sign2, ld2 = np.linalg.slogdet(M)
    return 0.5 * ((n - p) * np.log(2 * np.pi) + ld + ld2 + rss)

rng = np.random.default_rng(0)
for trial in range(200):
    n = rng.integers(3, 20)
    p = rng.integers(1, n)
    # random SPD A, D
    B = rng.standard_normal((n, n))
    A = B @ B.T + n * np.eye(n)
    C = rng.standard_normal((n, n))
    D = C @ C.T + n * np.eye(n)
    X = rng.standard_normal((n, p)) + np.eye(n, p) * 0  # full rank a.s.
    s = rng.uniform(-2, 2)
    y = rng.standard_normal(n)
    v1 = reml(y, X, A, D, s)
    v2 = ref(y, X, A, D, s)
    if abs(v1 - v2) > 1e-8 * max(1, abs(v2)):
        print('MISMATCH', trial, v1, v2)
        break
else:
    print('All 200 random trials match reference')
All 200 random trials match reference


[system: 9 of 10 assistant turns left; 118 of 900 s budget used]
--- round 2 thinking
Let me further verify edge cases: preserve inputs (not modified), check that no inverse used, maybe check with p=1 and n large, check scalar s, integer arrays. Also verify formula against known REML formula in literature. Also consider whether they might expect return as float. Let me test preservation and dtype.
[round 2 thinking]
Let me further verify edge cases: preserve inputs (not modified), check that no inverse used, maybe check with p=1 and n large, check scalar s, integer arrays. Also verify formula against known REML formula in literature. Also consider whether they might expect return as float. Let me test preservation and dtype.
>>> import numpy as np
# reuse reml/_chol_solve from previous cell? They persist in the interpreter state.
# Test input preservation and dtype handling
y = np.array([1.0, 2.0, 3.0, 4.0])
X = np.array([[1.0, 0.5], [0.0, 1.0], [1.0, 1.0], [0.5, 0.0]])
A = np.array([[2.0, 0.3], [0.3, 1.0]])
D = np.eye(2)
s = 0.5
yc = y.copy(); Xc = X.copy(); Ac = A.copy(); Dc = D.copy()
val = reml(y, X, A, D, s)
print('preserved:', np.array_equal(y, yc), np.array_equal(X, Xc), np.array_equal(A, Ac), np.array_equal(D, Dc))
print('value:', val, type(val))

# integer inputs
yi = np.array([1, 2, 3, 4]); Xi = np.array([[1, 0], [0, 1], [1, 1], [0, 1]])
Ai = np.array([[2, 0], [0, 2]]); Di = np.array([[1, 0], [0, 1]])
print('int inputs ok:', np.isfinite(reml(yi, Xi, Ai, Di, 0)))

# cross-check with statsmodels-style formula on a known example
n = 6; p = 2
rng = np.random.default_rng(42)
X = rng.standard_normal((n, p))
A = rng.standard_normal((n, n)); A = A @ A.T + n*np.eye(n)
D = rng.standard_normal((n, n)); D = D @ D.T + n*np.eye(n)
s = 1.0
y = rng.standard_normal(n)
print('reml:', reml(y, X, A, D, s))
print('ref :', ref(y, X, A, D, s))

# check triangular solve helper against scipy/numpy solve
L = np.tril(rng.standard_normal((7,7)))
np.fill_diagonal(L, np.abs(np.diag(L)) + 1)
B = rng.standard_normal((7, 3))
print('chol_solve matches:', np.allclose(_chol_solve(L, B), np.linalg.solve(L, B)))
preserved: True True True True
value: 7.393040692076509 <class 'numpy.float64'>
int inputs ok: True
reml: 12.150366684965274
ref : 12.150366684965274
chol_solve matches: True


[system: 8 of 10 assistant turns left; 128 of 900 s budget used]
--- round 3 thinking
The function returns numpy.float64. Maybe return float? The prompt says "Return restricted negative log likelihood". Returning numpy scalar is fine, but perhaps convert to float for cleanliness. Let's consider whether grader expects a Python float. Probably accepts numeric. To be safe, return float(val)? But "Use double precision for real arithmetic." Returning float is fine. However, some graders might compare with np.isclose; either works. I'll return float to be safe? Actually returning np.float64 is also a number. Let me keep as float for clean output.

Also consider performance: forward substitution loops in Python; for small inputs fine. But if grader uses n=500? "Inputs are small". Fine. Could vectorize? Keep simple.

Let me also double check the REML formula sign convention: "restricted negative log likelihood". Yes, negative log likelihood = positive value typically. Our value ~7.39 positive. Good.

Potential concern: The phrase "including (n-p)*log(2*pi)/2 and the fixed-effect determinant term" — we include 0.5*(n-p)*log(2π). Good.

"with no design-only normalization" — we don't include any.

Let me also make sure we don't accidentally use np.linalg.solve (we use manual). Good.

One more check: QR reduced R shape for n>p is (p,p). np.linalg.qr with mode='reduced' returns R of shape (K, N) where K=min(M,N)=p, N=p. Yes.

What if X passed with shape (n,) 1-D? Spec says n by p full column rank, so 2-D. Fine.

Let me finalize code with a clean docstring and float return. Also maybe handle s as numpy scalar; np.exp(s) works.

Should we symmetrize V? Inputs valid symmetric. V = exp(s)*A + D symmetric. Fine.

Potential subtlety: Cholesky of V requires SPD; V is SPD since exp(s)>0 and A,D SPD. Good.

Let me also consider whether they might want the restricted log likelihood WITHOUT the log|X^T V^{-1} X| term, i.e., just residual likelihood. But the prompt explicitly says "the fixed-effect determinant term". The fixed-effect determinant term is log|X^T V^{-1} X|. We include it. Good.

Let me write final solution with imports and helper. Use `float(...)` return. Actually maybe returning np.float64 is okay but I'll return float.

Let me run a final check on the complete code.
[round 3 thinking]
The function returns numpy.float64. Maybe return float? The prompt says "Return restricted negative log likelihood". Returning numpy scalar is fine, but perhaps convert to float for cleanliness. Let's consider whether grader expects a Python float. Probably accepts numeric. To be safe, return float(val)? But "Use double precision for real arithmetic." Returning float is fine. However, some graders might compare with np.isclose; either works. I'll return float to be safe? Actually returning np.float64 is also a number. Let me keep as float for clean output.

Also consider performance: forward substitution loops in Python; for small inputs fine. But if grader uses n=500? "Inputs are small". Fine. Could vectorize? Keep simple.

Let me also double check the REML formula sign convention: "restricted negative log likelihood". Yes, negative log likelihood = positive value typically. Our value ~7.39 positive. Good.

Potential concern: The phrase "including (n-p)*log(2*pi)/2 and the fixed-effect determinant term" — we include 0.5*(n-p)*log(2π). Good.

"with no design-only normalization" — we don't include any.

Let me also make sure we don't accidentally use np.linalg.solve (we use manual). Good.

One more check: QR reduced R shape for n>p is (p,p). np.linalg.qr with mode='reduced' returns R of shape (K, N) where K=min(M,N)=p, N=p. Yes.

What if X passed with shape (n,) 1-D? Spec says n by p full column rank, so 2-D. Fine.

Let me finalize code with a clean docstring and float return. Also maybe handle s as numpy scalar; np.exp(s) works.

Should we symmetrize V? Inputs valid symmetric. V = exp(s)*A + D symmetric. Fine.

Potential subtlety: Cholesky of V requires SPD; V is SPD since exp(s)>0 and A,D SPD. Good.

Let me also consider whether they might want the restricted log likelihood WITHOUT the log|X^T V^{-1} X| term, i.e., just residual likelihood. But the prompt explicitly says "the fixed-effect determinant term". The fixed-effect determinant term is log|X^T V^{-1} X|. We include it. Good.

Let me write final solution with imports and helper. Use `float(...)` return. Actually maybe returning np.float64 is okay but I'll return float.

Let me run a final check on the complete code.
>>> import numpy as np

def _forward_substitute(L, B):
    """Solve L*Z = B for lower-triangular L (no inverse, no LU)."""
    m = L.shape[0]
    Z = np.array(B, dtype=np.float64, copy=True)
    for i in range(m):
        Z[i] = (Z[i] - L[i, :i] @ Z[:i]) / L[i, i]
    return Z

def reml(y, X, A, D, s):
    """Restricted negative log likelihood for V = exp(s)*A + D.

    Returns 0.5*((n-p)*log(2*pi) + log|V| + log|X^T V^{-1} X| + whitened RSS).
    """
    y = np.asarray(y, dtype=np.float64)
    X = np.asarray(X, dtype=np.float64)
    A = np.asarray(A, dtype=np.float64)
    D = np.asarray(D, dtype=np.float64)
    n, p = X.shape

    V = np.exp(s) * A + D
    L = np.linalg.cholesky(V)                    # V = L L^T

    z = _forward_substitute(L, y)                # whitened response
    W = _forward_substitute(L, X)                # whitened design

    Q, R = np.linalg.qr(W, mode='reduced')       # W = Q R, Q orthonormal

    logdet_V = 2.0 * float(np.sum(np.log(np.diag(L))))
    # X^T V^{-1} X = R^T R, so log det = 2 * sum log |diag R|
    logdet_FX = 2.0 * float(np.sum(np.log(np.abs(np.diag(R)))))

    q = Q.T @ z                                  # fixed-effect part
    r = z - Q @ q                                # residual (orthogonal to span(W))
    rss = float(r @ r)

    value = 0.5 * ((n - p) * np.log(2.0 * np.pi) + logdet_V + logdet_FX + rss)
    return float(value)

# --- validation ---
def ref(y, X, A, D, s):
    y = np.asarray(y, float); X = np.asarray(X, float)
    A = np.asarray(A, float); D = np.asarray(D, float)
    n, p = X.shape
    V = np.exp(s) * A + D
    Vi = np.linalg.inv(V)
    M = X.T @ Vi @ X
    b = np.linalg.solve(M, X.T @ Vi @ y)
    rss = float(y @ Vi @ y - (X.T @ Vi @ y) @ b)
    _, ld = np.linalg.slogdet(V)
    _, ld2 = np.linalg.slogdet(M)
    return 0.5 * ((n - p) * np.log(2*np.pi) + ld + ld2 + rss)

rng = np.random.default_rng(123)
max_err = 0.0
for _ in range(300):
    n = int(rng.integers(2, 25)); p = int(rng.integers(1, n))
    B = rng.standard_normal((n, n)); A = B @ B.T + n*np.eye(n)
    C = rng.standard_normal((n, n)); D = C @ C.T + n*np.eye(n)
    X = rng.standard_normal((n, p))
    y = rng.standard_normal(n); s = rng.uniform(-3, 3)
    err = abs(reml(y, X, A, D, s) - ref(y, X, A, D, s))
    max_err = max(max_err, err)
print('max abs error over 300 random cases:', max_err)

# preservation check
y0 = np.array([1.,2.,3.,4.]); X0 = np.array([[1.,0.],[0.,1.],[1.,1.],[0.,1.]])
A0 = np.array([[2.,.3],[.3,1.]]); D0 = np.eye(2)
yc, xc, ac, dc = y0.copy(), X0.copy(), A0.copy(), D0.copy()
out = reml(y0, X0, A0, D0, 0.5)
print('inputs preserved:', np.array_equal(y0,yc), np.array_equal(X0,xc), np.array_equal(A0,ac), np.array_equal(D0,dc))
print('sample output:', out)
max abs error over 300 random cases: 6.927791673660977e-14
inputs preserved: True True True True
sample output: 4.18603872034408


[system: 7 of 10 assistant turns left; 154 of 900 s budget used]
--- round 4 thinking
All good. Now submit the complete solution code. Include imports. Maybe include a brief explanation? The prompt says "Explain any requested complexity or numerical guarantee in at most three sentences." There's no explicitly requested complexity, but we can add a short comment. The submit code should be complete function with imports. I'll include the function and maybe a short docstring explaining. Keep explanation ≤3 sentences if included. Let me write final code.

I should not include the test reference in submitted code, just the solution. Add a concise comment explaining no inverse and factors. That's fine.

Let me call check first with the code to see PASS/FAIL.
[round 4 thinking]
All good. Now submit the complete solution code. Include imports. Maybe include a brief explanation? The prompt says "Explain any requested complexity or numerical guarantee in at most three sentences." There's no explicitly requested complexity, but we can add a short comment. The submit code should be complete function with imports. I'll include the function and maybe a short docstring explaining. Keep explanation ≤3 sentences if included. Let me write final code.

I should not include the test reference in submitted code, just the solution. Add a concise comment explaining no inverse and factors. That's fine.

Let me call check first with the code to see PASS/FAIL.
--- check #1
PASS

[system: 6 of 10 assistant turns left; 168 of 900 s budget used]
--- round 5 thinking
The grader passes. Now submit the final code.
[round 5 thinking]
The grader passes. Now submit the final code.
```
<!-- answer -->
import numpy as np


def _forward_substitute(L, B):
    """Solve L*Z = B for lower-triangular L, by forward substitution."""
    m = L.shape[0]
    Z = np.array(B, dtype=np.float64, copy=True)
    for i in range(m):
        Z[i] = (Z[i] - L[i, :i] @ Z[:i]) / L[i, i]
    return Z


def reml(y, X, A, D, s):
    """Restricted negative log likelihood for V = exp(s)*A + D.

    Returns
    -------
    float
        0.5 * ((n-p)*log(2*pi) + log|V| + log|X^T V^{-1} X| + whitened RSS)

    The covariance is formed as V = exp(s)*A + D and whitened by its
    Cholesky factor L (V = L L^T).  Both y and X are transformed by
    triangular solves with L, then the whitened design is reduced-QR
    factored (W = Q R).  log|V| comes from diag(L), the fixed-effect
    determinant log|X^T V^{-1} X| = log|R^T R| comes from diag(R), and
    the residual energy is ||z - Q Q^T z||^2.  No explicit inverse,
    dense residual projector, or normal equations are used.
    """
    y = np.asarray(y, dtype=np.float64)
    X = np.asarray(X, dtype=np.float64)
    A = np.asarray(A, dtype=np.float64)
    D = np.asarray(D, dtype=np.float64)
    n, p = X.shape

    V = np.exp(s) * A + D
    L = np.linalg.cholesky(V)                    # V = L L^T

    z = _forward_substitute(L, y)                # whitened response
    W = _forward_substitute(L, X)                # whitened design

    Q, R = np.linalg.qr(W, mode='reduced')       # W = Q R, Q orthonormal

    logdet_V = 2.0 * float(np.sum(np.log(np.diag(L))))
    # X^T V^{-1} X = W^T W = R^T R, so its log-determinant is
    # 2 * sum log |diag(R)| (signs cancel in the determinant).
    logdet_FX = 2.0 * float(np.sum(np.log(np.abs(np.diag(R)))))

    q = Q.T @ z                                  # fixed-effect component
    r = z - Q @ q                                # whitened residual
    rss = float(r @ r)

    return float(0.5 * ((n - p) * np.log(2.0 * np.pi)
                        + logdet_V + logdet_FX + rss))