<!-- profile=swift-qwen4-bench qid=15 wall=49.6s completion_tokens=3149 rounds=3 execs=1 checks=1 mode=agentic repl=yes check_tool=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T18:29:29 -->
<!-- tool transcript (not submitted) -->
```
--- round 1 thinking
We need implement ols_hc3(X, y) returning theta, cov, resid, df. Need compute Cholesky of X^T X, solve triangular for inverse. Use scipy.linalg? Problem says NumPy; can use scipy.linalg? Better pure numpy with cholesky and solve triangular via scipy? Use numpy only: np.linalg.cholesky, then need solve triangular systems. Can use scipy.linalg.solve_triangular, but "Use Python 3 with NumPy" maybe scipy available? Simpler: use np.linalg.solve? Explicit inverse via np.linalg.inv? Requirement says obtain (X^T X)^-1 from Cholesky factorization rather than explicit inverse. We can compute G = L^{-1} using forward substitution. Implement triangular solve manually with loops or use scipy.linalg.solve_triangular. Pure numpy loop p maybe okay. Or use np.linalg.inv(L) is inverse of triangular not explicit inverse of XTX? That's still inverse but from Cholesky factor; requirement likely means avoid inverse of X^T X. But "rather than an explicit inverse" likely means compute inverse via Cholesky solve. We can use scipy.linalg.cho_factor? That uses Cholesky and solves. scipy.linalg.solve_triangular or solve. If scipy allowed, easiest. But "NumPy" perhaps prefer numpy only. We can implement forward substitution for inverse L^{-1} using scipy.linalg.solve_triangular with lower=True. Let's consider robust pure numpy function.

Approach:
XtX = X.T @ X
L = np.linalg.cholesky(XtX)  # lower
Need XtXinv = L^{-T} L^{-1}? Actually XtX = L L^T, inverse = L^{-T} L^{-1}. Compute Linv = inv(L) using forward substitution. Then XtXinv = Linv.T @ Linv.

To compute Linv (inverse of lower triangular), solve L z = e_j for each column. Vectorized? Could implement loop over j. p likely modest. Or use scipy.linalg.solve_triangular(L, np.eye(p), lower=True). If SciPy not imported? We can import scipy.linalg and use solve_triangular, but problem says NumPy. Maybe allowed to use scipy? Let's avoid scipy for portability. Implement forward substitution vectorized? We need inverse L. For lower triangular L, solve L x = b. Forward substitution:
for i in range(p):
    x[i] = (b[i] - L[i,:i] @ x[:i]) / L[i,i]
For inverse, do for each column e_j. Loop over j and i => O(p^2) with small p; fine. Could vectorize over columns for each i:
X = np.zeros((p,p))
for i in range(p):
    X[i,i] = 1/L[i,i]
    X[i,i+1:] = ... need compute row i of inverse: Linv[i,i] = 1/L[i,i]; for j>i: Linv[i,j] = - (L[i,i:j] @ Linv[i:j,j]) / L[i,i]? Since lower L, inverse lower triangular. Formula for row i: sum_{k<i?} Let's derive. Solve L Z = I. Row i of Z satisfies sum_{k<=i} L[i,k] Z[k,j] = delta_ij. For j < i? Z[k,j] for k<=i known. Easier compute column by column.

Could use np.linalg.inv(L) as inverse triangular, but that's an inverse of triangular. The phrase "rather than an explicit inverse" likely means not np.linalg.inv(XtX); using inv(L) is from Cholesky factor but still an explicit inverse. Better implement triangular solve.

Maybe implement forward substitution function for matrix RHS:
def inv_lower_triangular(L):
    p = L.shape[0]
    Linv = np.zeros((p,p), dtype=float)
    for i in range(p):
        # solve for rows? For column j:
    for j in range(p):
        for i in range(p):
            if i<j: continue
            val = 1.0 if i==j else 0.0
            # x[i] = (val - sum L[i,k]*x[k])/L[i,i]
            Linv[i,j] = (val - L[i,:i] @ Linv[:i,j]) / L[i,i]
This is O(p^2) and fine.

Then XtXinv = Linv.T @ Linv.

Theta = XtXinv @ X.T @ y (solve via theta = Linv.T @ (Linv @ X.T y)? Need solve XTX theta = XTy. Since XTX = L L^T. Solve L z = XTy (forward), then L^T theta = z (back substitution). Implement triangular solve for RHS with one column. Or compute XtXinv explicitly and multiply. Requirement only says obtain (X^T X)^-1 from Cholesky factorization rather than explicit inverse. So computing XtXinv via Linv.T@Linv is fine.

Compute resid = y - X @ theta.
h = rowwise sum (X @ XtXinv * X)?? h_i = sum x_i * (XtXinv x_i) = einsum('ij,jk,ik->i', X, XtXinv, X). Clip [0, 0.99].
HC3 cov = 
[round 1 thinking]
We need implement ols_hc3(X, y) returning theta, cov, resid, df. Need compute Cholesky of X^T X, solve triangular for inverse. Use scipy.linalg? Problem says NumPy; can use scipy.linalg? Better pure numpy with cholesky and solve triangular via scipy? Use numpy only: np.linalg.cholesky, then need solve triangular systems. Can use scipy.linalg.solve_triangular, but "Use Python 3 with NumPy" maybe scipy available? Simpler: use np.linalg.solve? Explicit inverse via np.linalg.inv? Requirement says obtain (X^T X)^-1 from Cholesky factorization rather than explicit inverse. We can compute G = L^{-1} using forward substitution. Implement triangular solve manually with loops or use scipy.linalg.solve_triangular. Pure numpy loop p maybe okay. Or use np.linalg.inv(L) is inverse of triangular not explicit inverse of XTX? That's still inverse but from Cholesky factor; requirement likely means avoid inverse of X^T X. But "rather than an explicit inverse" likely means compute inverse via Cholesky solve. We can use scipy.linalg.cho_factor? That uses Cholesky and solves. scipy.linalg.solve_triangular or solve. If scipy allowed, easiest. But "NumPy" perhaps prefer numpy only. We can implement forward substitution for inverse L^{-1} using scipy.linalg.solve_triangular with lower=True. Let's consider robust pure numpy function.

Approach:
XtX = X.T @ X
L = np.linalg.cholesky(XtX)  # lower
Need XtXinv = L^{-T} L^{-1}? Actually XtX = L L^T, inverse = L^{-T} L^{-1}. Compute Linv = inv(L) using forward substitution. Then XtXinv = Linv.T @ Linv.

To compute Linv (inverse of lower triangular), solve L z = e_j for each column. Vectorized? Could implement loop over j. p likely modest. Or use scipy.linalg.solve_triangular(L, np.eye(p), lower=True). If SciPy not imported? We can import scipy.linalg and use solve_triangular, but problem says NumPy. Maybe allowed to use scipy? Let's avoid scipy for portability. Implement forward substitution vectorized? We need inverse L. For lower triangular L, solve L x = b. Forward substitution:
for i in range(p):
    x[i] = (b[i] - L[i,:i] @ x[:i]) / L[i,i]
For inverse, do for each column e_j. Loop over j and i => O(p^2) with small p; fine. Could vectorize over columns for each i:
X = np.zeros((p,p))
for i in range(p):
    X[i,i] = 1/L[i,i]
    X[i,i+1:] = ... need compute row i of inverse: Linv[i,i] = 1/L[i,i]; for j>i: Linv[i,j] = - (L[i,i:j] @ Linv[i:j,j]) / L[i,i]? Since lower L, inverse lower triangular. Formula for row i: sum_{k<i?} Let's derive. Solve L Z = I. Row i of Z satisfies sum_{k<=i} L[i,k] Z[k,j] = delta_ij. For j < i? Z[k,j] for k<=i known. Easier compute column by column.

Could use np.linalg.inv(L) as inverse triangular, but that's an inverse of triangular. The phrase "rather than an explicit inverse" likely means not np.linalg.inv(XtX); using inv(L) is from Cholesky factor but still an explicit inverse. Better implement triangular solve.

Maybe implement forward substitution function for matrix RHS:
def inv_lower_triangular(L):
    p = L.shape[0]
    Linv = np.zeros((p,p), dtype=float)
    for i in range(p):
        # solve for rows? For column j:
    for j in range(p):
        for i in range(p):
            if i<j: continue
            val = 1.0 if i==j else 0.0
            # x[i] = (val - sum L[i,k]*x[k])/L[i,i]
            Linv[i,j] = (val - L[i,:i] @ Linv[:i,j]) / L[i,i]
This is O(p^2) and fine.

Then XtXinv = Linv.T @ Linv.

Theta = XtXinv @ X.T @ y (solve via theta = Linv.T @ (Linv @ X.T y)? Need solve XTX theta = XTy. Since XTX = L L^T. Solve L z = XTy (forward), then L^T theta = z (back substitution). Implement triangular solve for RHS with one column. Or compute XtXinv explicitly and multiply. Requirement only says obtain (X^T X)^-1 from Cholesky factorization rather than explicit inverse. So computing XtXinv via Linv.T@Linv is fine.

Compute resid = y - X @ theta.
h = rowwise sum (X @ XtXinv * X)?? h_i = sum x_i * (XtXinv x_i) = einsum('ij,jk,ik->i', X, XtXinv, X). Clip [0, 0.99].
HC3 cov = 
>>> import numpy as np

def ols_hc3(X, y):
    X = np.asarray(X, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    n, p = X.shape
    XtX = X.T @ X
    L = np.linalg.cholesky(XtX)
    # Inverse of the Cholesky factor (lower triangular) by forward substitution.
    Linv = np.zeros((p, p), dtype=np.float64)
    for j in range(p):
        for i in range(j, p):
            rhs = 1.0 if i == j else 0.0
            Linv[i, j] = (rhs - L[i, :i] @ Linv[:i, j]) / L[i, i]
    XtXinv = Linv.T @ Linv
    theta = XtXinv @ (X.T @ y)
    resid = y - X @ theta
    h = np.einsum('ij,jk,ik->i', X, XtXinv, X)
    h = np.clip(h, 0.0, 0.99)
    w = resid * resid / ((1.0 - h) * (1.0 - h))
    cov = XtXinv @ ((X * w[:, None]).T @ X) @ XtXinv
    cov = 0.5 * (cov + cov.T)
    return theta, cov, resid, int(n - p)

# tests
rng = np.random.default_rng(0)
X = rng.normal(size=(50, 4))
true = np.array([1.0, -2.0, 0.5, 0.0])
y = X @ true + rng.normal(scale=0.3, size=50)
theta, cov, resid, df = ols_hc3(X, y)
print(theta, theta.shape, cov.shape, resid.shape, df)
# Compare with naive using explicit inverse
B = np.linalg.inv(X.T @ X)
th = B @ (X.T @ y)
r = y - X @ th
lev = np.einsum('ij,jk,ik->i', X, B, X)
lev = np.clip(lev, 0, 0.99)
w = r*r/(1-lev)**2
C = B @ ((X*w[:,None]).T @ X) @ B
print(np.max(np.abs(theta-th)), np.max(np.abs(cov-C)), np.max(np.abs(resid-r)))
print(np.max(np.abs(cov - cov.T)))
[ 1.00408024 -2.00320918  0.49909317  0.07283274] (4,) (4, 4) (50,) 46
4.440892098500626e-16 4.7704895589362195e-18 1.7763568394002505e-15
0.0


[system: 9 of 10 assistant turns left; 35 of 900 s budget used]
--- round 2 thinking
Need ensure no hidden issue: Inputs valid finite n>p. Preserve inputs. Return shapes and int. cov symmetric. Good.

Could there be concern about full-column-rank and Cholesky failing? Inputs valid. Good.

Need maybe use scipy? no.

Submit complete solution code. Include imports. Maybe include docstring. Need at most three sentences explanation? The final answer can include code only. We can include comments. Let's check with grader maybe. Use check.
[round 2 thinking]
Need ensure no hidden issue: Inputs valid finite n>p. Preserve inputs. Return shapes and int. cov symmetric. Good.

Could there be concern about full-column-rank and Cholesky failing? Inputs valid. Good.

Need maybe use scipy? no.

Submit complete solution code. Include imports. Maybe include docstring. Need at most three sentences explanation? The final answer can include code only. We can include comments. Let's check with grader maybe. Use check.
--- check #1
PASS

[system: 8 of 10 assistant turns left; 43 of 900 s budget used]
--- round 3 thinking
Need final answer with code. Could include brief explanation at most 3 sentences. The user asks implement; submit complete final solution code. We can give code block. Maybe include explanation sentence. Keep concise. Use submit tool? The instructions: call submit with complete final solution code. We need use submit function. We already checked. Now submit.
[round 3 thinking]
Need final answer with code. Could include brief explanation at most 3 sentences. The user asks implement; submit complete final solution code. We can give code block. Maybe include explanation sentence. Keep concise. Use submit tool? The instructions: call submit with complete final solution code. We need use submit function. We already checked. Now submit.
```
<!-- answer -->
import numpy as np


def ols_hc3(X, y):
    """Return OLS estimate, HC3 covariance, residuals, and df.

    The normal matrix is factorized by Cholesky; its inverse is formed from the
    inverse of the Cholesky factor via forward substitution, not by an explicit
    matrix inverse.
    """
    X = np.asarray(X, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    n, p = X.shape

    XtX = X.T @ X
    L = np.linalg.cholesky(XtX)

    # Inverse of the lower Cholesky factor, computed by forward substitution.
    Linv = np.zeros((p, p), dtype=np.float64)
    for j in range(p):
        for i in range(j, p):
            rhs = 1.0 if i == j else 0.0
            Linv[i, j] = (rhs - L[i, :i] @ Linv[:i, j]) / L[i, i]

    XtXinv = Linv.T @ Linv
    theta = XtXinv @ (X.T @ y)
    resid = y - X @ theta

    h = np.einsum('ij,jk,ik->i', X, XtXinv, X)
    h = np.clip(h, 0.0, 0.99)
    w = resid * resid / ((1.0 - h) * (1.0 - h))

    cov = XtXinv @ ((X * w[:, None]).T @ X) @ XtXinv
    cov = 0.5 * (cov + cov.T)
    return theta, cov, resid, int(n - p)