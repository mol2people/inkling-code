<!-- profile=inkling-pi qid=15 wall=90.4s completion_tokens=5051 reasoning_tokens=4662 finish=stop max_tokens=16384 temperature=1.0 ts=2026-12-14T03:26:46 -->
<!-- reasoning trace (not submitted) -->
We need answer with complete function with imports/headers. Need implement reml(y,X,A,D,s) for covariance V=exp(s)*A+D with symmetric positive definite A,D and full column rank X. Return restricted negative log likelihood including (n-p)*log(2*pi)/2 and fixed-effect determinant term, with no design-only normalization. Use Cholesky whitening of y and X, then reduced QR on whitened design. Compute residual energy and both log determinants from these factors. No explicit inverse, dense residual projector or normal equations. Inputs small, well-conditioned float arrays.

Need parse exact definition of restricted negative log likelihood. Standard REML (restricted maximum likelihood) for mixed model: y = X beta + ... covariance V = exp(s) A + D. Negative log likelihood restricted: 0.5 [ log|V| + y^T V^{-1} y + (n-p) log(2 pi) - log|X^T V^{-1} X| ]? Need include fixed-effect determinant term. Let's derive.

Full likelihood negative log: 0.5( log|V| + y^T V^{-1} y + n log(2pi) ). Conditional on estimated fixed effects, restricted likelihood: p(y; beta_hat profile) = |X^T V^{-1} X|^{-1/2} |V|^{-1/2} exp(-0.5 y^T P y) * (2pi)^{-(n-p)/2}. Restricted negative log-likelihood = 0.5 [ log|V| + y^T P y + (n-p) log(2pi) + log|X^T V^{-1} X| ]? Let's derive precisely.

Given model y = X beta + eps, eps ~ N(0,V). Profile likelihood (conditional on beta): wrt beta, MLE beta_hat = (X^T V^{-1} X)^{-1} X^T V^{-1} y. Profile likelihood value: L_p = (2 pi)^{-n/2} |V|^{-1/2} exp(-1/2 [ y^T V^{-1} y - y^T V^{-1} X (X^T V^{-1} X)^{-1} X^T V^{-1} y ] ). This equals (2pi)^{-n/2}|V|^{-1/2} exp(-1/2 y^T (V^{-1} - V^{-1} X (X^T V^{-1} X)^{-1} X^T V^{-1}) y). The restricted likelihood is L_r = L_p * |X^T V^{-1} X|^{1/2} (2pi?) Let's recall known REML criterion.

Common REML negative log-likelihood (ignoring constants): 0.5 [ (n-p) log(2pi) + log|V| + y^T P y + log|X^T V^{-1} X| ] where P = V^{-1/2} - V^{-1/2} X... something. Roeder 1978: -2 l_R = log|V| + y^T P y + |X^T V^{-1} X|? No.

Let's derive carefully.

Restricted log likelihood: log L_R = log L_p + 0.5 log |X^T V^{-1} X| + 0.5 p log(2 pi)? Hmm. Let's derive from conditioning on y? There are formulations.

Standard mixed model REML log-likelihood:

l_R = -0.5 [ log|V| + y^T (V^{-1} - V^{-1} X (X^T V^{-1} X)^{-1} X^T V^{-1}) y + (n-p) log(2 pi) + log|X^T V^{-1} X| ] ?

Wait there are two terms involving determinant: In marginal likelihood profile: l_p = -0.5 [log|V| + y^T V^{-1} y + n log(2pi) - 0.5 log|X^T V^{-1} X|?]. Let's compute.

Let Q = V^{-1} - V^{-1} X (X^T V^{-1} X)^{-1} X^T V^{-1}. y^T Q y = y^T V^{-1} y - y^T V^{-1} X (X^T V^{-1} X)^{-1} X^T V^{-1} y. Define quadratic. Profile likelihood l_p = -0.5 [ y^T Q y + log|V| + n log(2pi) ]? But dimensions: y^T Q y is Schur complement of quadratic? Actually the profile maximum over beta of Gaussian density: 

L = (2pi)^{-n/2} |V|^{-1/2} exp(-0.5 ||V^{-1/2}(y - X beta)||^2). Max over beta: beta_hat. At beta_hat, exponent = -0.5 [ y^T V^{-1} y - b^T ... ] = -0.5 y^T Q y. So l_p = -0.5 y^T Q y -0.5 log|V| -0.5 n log(2pi). 

But I recall l_R = l_p + 0.5 log|X^T V^{-1} X| + ...? Let's derive from integrate over beta with improper prior: p(y | beta) p(beta). Marginal = integral. Restricted likelihood = p(y | sufficient invariants) = p(y) p(beta|y) p(beta|data?) no.

Known formula: REML score: l_REML = -0.5 ( log|V| + y^T P y + (n - p) log(2pi) + log|X^T V^{-1} X| )? Let's verify dimension and special case X=0 (p=0): should equal plain log-likelihood? For p=0, X^T V^{-1} X is 0x0 determinant = 1 (log=0), n-p = n. Formula gives -0.5(log|V| + y^T V^{-1} y + n log(2pi) + 0). Correct because Q = V^{-1}. Good, matches l_p at beta absent. 

Test p=n? X invertible (but p<n required). If p=n (observations count), n-p=0, formula would be -0.5(log|V| + y^T Q y + log|X^T V^{-1}X|). Q should be zero? With p=n and full column rank, y = Xb + eps: after eliminating beta, y is exactly known? Actually y = X beta with no residual in space; y^T Q y =? Q = V^{-1} - V^{-1} X (X^T V^{-1} X)^{-1} X^T V^{-1}. This is the precision of y conditional on X? If p=n, X invertible. Then X^T V^{-1} X invertible p x p. Q = V^{-1} X [ (X^T X?) ]... Let's compute inverse? Matrix identity: V^{-1} - V^{-1} X (X^T V^{-1} X)^{-1} X^T V^{-1} = (V + X X^T? no). Actually Woodbury: (I - V^{-1} X (X^T V^{-1} X)^{-1} X^T) V^{-1}? Hmm not needed. Determinant identity: |V| |X^T V^{-1} X| = |V^{1/2}?| Actually |X^T V^{-1} X| = |X| ... Known: log|V| + log|X^T V^{-1} X| = log|XX^T|? no. There is identity log|X^T V^{-1} X| = log|X^T X|? no.

OK, the common REML criterion (restricted negative log-likelihood) often:

rnl = 0.5 [ y^T P y + log|V| + log|X^T V^{-1} X| + (n-p) log(2pi) ]

where P = V^{-1} - V^{-1} X (X^T V^{-1} X)^{-1} X^T V^{-1}. Yes I recall: ReML II (restricted maximum likelihood) uses determinant of y^T (V^{-1} - V^{-1} X (X^T V^{-1} X)^{-1} X^T V^{-1}) y + log|V| + log|X^T V^{-1} X|. This is exactly this. With (n-p) log(2pi)/2. Let's check p=0: log|X^T V^{-1} X| = 0, y^T P y = y^T V^{-1} y, matches. Good.

The problem statement: "Return restricted negative log likelihood including (n-p)*log(2*pi)/2 and the fixed-effect determinant term, with no design-only normalization. Use Cholesky whitening of y and X, then reduced QR on the whitened design. Compute the residual energy and both log determinants from these factors. No explicit inverse, dense residual projector or normal equations."

So algorithm: V = exp(s)*A + D. Cholesky V = L L^T. Whiten: W = L^{-1} y? Actually define whitened data: L^{-1} y and L^{-1} X. Compute Ybar = solve(L, y); Xbar = solve(L, X) (n x p). Then reduced QR of Xbar: Xbar = Q R, where Q is n x p (or n x r reduced). Residual energy: || (I - Q Q^T) Ybar ||^2 = ||Ybar||^2 - ||R^T Q^T? Or via QR's R: If QR without full pivoting, Xbar = Q R. Then Q^T Ybar = R^T Q^T Ybar? Trick: ||Ybar - Q (Q^T Ybar)||^2 = ||Ybar||^2 - ||Q^T Ybar||^2. But we can compute q^T ybar via Q's first p columns. If using np.linalg.qr with mode='reduced', Q has shape n x p (if mode='reduced' returns Q's first min(n,p) columns; with n>p, Q n x p), R p x p. Compute Qy = Q.T? We need residual energy ||Ybar - Q Q^T Ybar||^2. = ||Ybar||^2 - ||Q^T Ybar||^2 since Q orthonormal. Yes.

Log dets: log|V| = 2 log|L| = 2 * sum(log(diag(L))). Both log determinants: log|V| and log|X^T V^{-1} X|. Second determinant: X^T V^{-1} X = (L^{-1} X)^T (L^{-1} X) = Xbar^T Xbar = (R^T Q^T)(Q R) = R^T R. So log|X^T V^{-1} X| = log|R^T R| = 2 sum(log|diag(R)|). Since R is upper triangular full column rank. Good.

Now restricted negative log likelihood: 0.5 [ y_res_energy + (n-p)*log(2*pi) + log|V| + log|X^T V^{-1} X| ]. Or 0.5 [ residual_energy + logV + logXtVinvX + (n-p)*log(2pi) ]. This is equivalent: 0.5 y^T P y + 0.5 log|V| + 0.5 log|X^T V^{-1} X| + 0.5 (n-p) log(2pi). Yes.

Check: 0.5 [ y^T P y + log|V| + log|X^T V^{-1} X| + (n-p) log(2pi) ] — yes.

Need be careful: "restricted negative log likelihood including (n-p)*log(2*pi)/2 and the fixed-effect determinant term, with no design-only normalization." That means we include (n-p) log(2pi)/2 and determinant term log|X^T V^{-1} X|. No extra normalization. Good.

Cholesky whitening of y and X: compute L = Cholesky(V) lower. Compute Yw = solve(L, y); Xw = solve(L, X). "No explicit inverse": use np.linalg.solve or scipy? Use numpy: scipy.linalg? The environment says NumPy. Use numpy.linalg.solve(L, Yw). For X: scipy may not be imported; numpy solve works for matrix RHS. X n x p, solve(L, X) returns n x p. Good.

Reduced QR: np.linalg.qr(Xw) with mode='reduced'. Q: shape (n, p). R: (p,p). Check: reduced qr returns Q of shape (n, min(n,p)); mode='reduced' returns Q's first min(n,p) columns. Yes.

Then Q^H Ybar = dot? Qy = Q.T @ Ybar (p-vector). Residual energy = norm(Ybar)^2 - norm(Qy)^2. Note: ||Qy||^2 = Qy @ Qy (real). Good.

Log dets: logV = 2 * sum(log(diag(L))). Use log of absolute diagonal; Cholesky returns L with positive diagonal, use diag(L). logXtVinvX = 2 * sum(log(abs(diag(R)))). Since R full rank, diag diag positive if using np.linalg.qr (R diagonal could be negative because numpy QR uses signs? np.linalg.qr guarantees R diagonal can have arbitrary sign? Actually LAPACK geqrf returns diagonal of R possibly negative. Sign determined by Q convention; abs to be safe.

Need ensure full column rank validation? Inputs stated valid. Could optionally check but not required. "Each question stands alone. Submit a complete function with imports or headers." So output should be a Python code block with function and imports.

Potential subtlety: "restricted negative log likelihood including (n-p)*log(2*pi)/2". If returning float. Include (n-p) full. 

We should also maybe use scipy? No. Just numpy.

"Compute the residual energy and both log determinants from these factors." Both log determinants = log|V| and log|X^T V^{-1} X|.

Potential concern: reduced QR on whitened design: Q basis orthonormal; residual ybar orthogonal to col span. Residual energy = ||Ybar||^2 - Qy^T Qy. Correct.

Let's also include docstring? Fine.

Could use torch? no.

Need not compute p fixed effects MLE. No normal equations.

One subtlety: Cholesky whitening "of y and X" = solve with L; yes.

Let's produce code:

import numpy as np
from numpy.linalg import cholesky, solve, qr

def reml(y, X, A, D, s):
    y = np.asarray(y, dtype=np.float64).ravel()? Inputs likely 1D. Could do np.atleast_1d.
    X=np.asarray(X)
    A=np.asarray(A); D=np.asarray(D)
    V = np.exp(s)*A + D
    L = np.linalg.cholesky(V)
    n = y.shape[0]
    p = X.shape[1]
    Ybar = solve(L, y)
    Xbar = solve(L, X)
    Q, R = np.linalg.qr(Xbar, mode='reduced')
    Qy = Q.T @ Ybar
    res_energy = ybar... = np.dot(Ybar, Ybar) - np.dot(Qy, Qy)
    log_V = 2.0 * np.log(np.diag(L)).sum()
    log_XtVinvX = 2.0 * np.log(np.abs(np.diag(R))).sum()
    return 0.5 * (res_energy + log_V + log_XtVinvX + (n-p)*np.log(2*np.pi))

Return float maybe. Ensure not explicit inverse. Good.

Check signs and dimensions. R n? qr with mode='reduced': (n, p) Q, (p, p) R. n>p. good.

Potential issue with cholesky diagonal: Cholesky returns positive diagonal. Use log(diag(L)).sum().

The restricted negative log likelihood maybe should also include log|V| once or sign? Full restricted negative log: 0.5 (log|V| + residual_energy + (n-p) log(2pi) + log|X^T V^{-1} X|). Yes.

Double-check the determinant term sign: It is + log|X^T V^{-1} X| inside braces. Known REML criterion: -2 l_R = y^T P y + log|V| + log|X^T V^{-1} X| + (n-p) log(2pi). Yes.

Some references: l_R = -0.5 (log|V| + log|X^T V^{-1} X| + y^T P y + (n-p) log(2pi)). Yes.

Now explanation at most three sentences: "Residual is whitened... log determinants via L and R; no inverse; O(n^3)" mention Cholesky O(n^3), QR O(n p^2), memory O(n^2) etc. Need at most three sentences. Could include a short note outside code? The user explicitly asks explain complexity/numerical guarantee in at most three sentences. We can give short answer before/after code. Ensure no hidden excessive explanation.

Need final answer only. We can include code and then sentence(s). Let's craft carefully.

Potential output format: "```python ... ```". Then short prose: "Complexity: one Cholesky O(n^3), solves O(n^2 p), reduced QR O(n p^2); deterministic. Numerical guarantee ..." at most three sentences. Keep concise.

One concern: inputs small well-conditioned. We don't need fallback.

"No design-only normalization" - i.e., do not divide by sqrt determinant of X^T X etc. Good.

Could also note real. Use .item? return float(value). fine.

Need maybe use scipy.linalg.cholesky? numpy Cholesky requires positive definite; V is fine.

Return float.

Let's finalize.
<!-- answer -->
```python
import numpy as np

def reml(y, X, A, D, s):
    y = np.asarray(y, dtype=np.float64).reshape(-1)
    X = np.asarray(X, dtype=np.float64)
    A = np.asarray(A, dtype=np.float64)
    D = np.asarray(D, dtype=np.float64)
    n, p = X.shape

    V = np.exp(s) * A + D
    L = np.linalg.cholesky(V)

    Ybar = np.linalg.solve(L, y)
    Xbar = np.linalg.solve(L, X)
    Q, R = np.linalg.qr(Xbar, mode="reduced")

    Qy = Q.T @ Ybar
    res_energy = float(Ybar @ Ybar - Qy @ Qy)
    log_V = 2.0 * np.sum(np.log(np.diag(L)))
    log_XtVinvX = 2.0 * np.sum(np.log(np.abs(np.diag(R))))
    return 0.5 * (res_energy + log_V + log_XtVinvX + (n - p) * np.log(2.0 * np.pi))
```

One Cholesky plus whitening solves and reduced QR gives O(n^3) time; residual energy and both log determinants come directly from L and R with no inverses or explicit projectors. With well-conditioned inputs the Cholesky/QR path is stable in double precision.