<!-- profile=inkling-pi qid=12 wall=185.3s completion_tokens=9475 reasoning_tokens=8833 finish=stop max_tokens=16384 temperature=1.0 ts=2026-12-14T03:22:15 -->
<!-- reasoning trace (not submitted) -->
We need answer implement spectrum(t,Q,L,f,Y). Need infer expected semantics. Need produce code presumably Python function. Need be careful.

Let's restate problem:

Python · Whitened spectrum
Each question stands alone. Submit a complete function with imports or headers. Use Python 3 with NumPy, base R, C11 or Go standard library as indicated. ...

Implement spectrum(t,Q,L,f,Y). t increasing float day vector length n, Q n x r orthonormal residual basis, L nonsingular r x r lower Cholesky factor, f nonempty vector frequencies cycles/day, Y B x n raw signals. Residual coordinates are Q.T times a column, then whiten by solving with L. At each frequency regress the transformed signals on identically transformed cosine and sine of elapsed time relative to t[0]. Return (B,len(f)) partial R² (explained fraction of transformed energy), zero for zero transformed energy. Project onto the left singular vectors with singular values strictly above 1e-10 times the largest per harmonic pair. Handle rank zero and one. No explicit inverse, normal equations or n by n projectors.

Need parse: "Residual coordinates are Q.T times a column, then whiten by solving with L." So for each signal column y, residual coords c = Q.T @ y (r vector). Then whiten by solving with L: since L lower Cholesky factor, solve L x = c? Need whiten = L^{-1} c maybe. "solving with L" -> x = solve(L, c). Because L lower triangular nonsingular. Then transformed signals: Ytilde = solve(L, Q.T @ Y.T).T? Let's define Y (B x n). For each column, c_b = Q.T Y[:,b] (r). x_b = L^{-1} c_b. Construct transformed signal matrix Z = (B x n)? Hmm "At each frequency regress the transformed signals on identically transformed cosine and sine of elapsed time relative to t[0]." Transformed signals are maybe dimensionless time series? Let's understand spectral whitening: Given orthonormal residual basis Q (n x r), and Cholesky factor L, residual covariance = Q L L^T Q^T? Whitening transforms data by L^{-T} Q^T? Let's derive: Residual coordinates c = Q^T y. Innovations/whitened coordinates = solve(L, c) if covariance = L L^T? If residuals y_res = L z (where z orthonormal noise?), y = Q L z. c = Q^T y = L z + Q^T Q_residual? Since Q orthonormal columns, Q^T y = L z (if y = Q L z exactly, Q^T y = L z). Whitening z = L^{-1} c. Yes.

Then "At each frequency regress the transformed signals on identically transformed cosine and sine of elapsed time relative to t[0]." Identically transformed cosine and sine of elapsed time: We need transform cosine/sine basis curves through same Q and L? Since regress transformed signals (length n each?) on transformed covariates. t[0] reference: tau = t - t[0]. cos(2pi f tau), sin(2pi f tau). Each is n-vector. Apply same transformation (Q^T then L solve) to each: define cos' = whiten(cos_vec) (r vector?) Wait transformed signals maybe still length n? Whitening only reduces dimension r. If we transform raw signal (length n) via Q^T then solve -> r-vector. Then regress transformed signals (r-vector per signal) on transformed cosine/sine (r-vector each) at frequency f -> 2-parameter regression -> partial R².

That fits: Q is residual basis (dimension r). Y raw signals B x n. Transform: for each column y, c = Q.T @ y (r), w = L \ c (r). So each signal becomes length-r vector. At frequency f, cos vector length n -> transform -> r vector; sin similarly -> r vector. Then regress each transformed signal (length r) on [cos', sin'] (r x 2). Partial R² = explained fraction of transformed energy: R² = SSR/SST? zero if transformed energy zero. "partial R²" maybe fraction explained by harmonic pair relative to full model? At each frequency regress transformed signals on identically transformed cosine and sine of elapsed time. Return partial R² (explained fraction of transformed energy). So R² for the two regressors. "Project onto the left singular vectors with singular values strictly above 1e-10 times the largest per harmonic pair. Handle rank zero and one. No explicit inverse, normal equations or n by n projectors." This suggests use SVD on a matrix per frequency to compute R² robustly. Need project signals onto left singular vectors of design matrix (transformed cosine and sine) with singular values > threshold. If design rank zero: zero R². Rank one: adjust? If rank one, design has one significant direction; R² computed from that one component? Need handle.

Let's parse hints. "No explicit inverse, normal equations or n by n projectors." So use np.linalg.lstsq / pinv? Or SVD on the 2-column design matrix. "Project onto the left singular vectors with singular values strictly above 1e-10 times the largest per harmonic pair." Design matrix is r x 2 per frequency; per harmonic pair means per (frequency, all signals? largest singular value of what). Hmm "singular values strictly above 1e-10 times the largest per harmonic pair" singular values of the harmonic pair regressors? Per harmonic pair = per frequency. Largest singular value = max across the two columns? Actually largest per harmonic pair likely the largest singular value of design matrix at that frequency. Keep singular vectors with singular value > 1e-10 * largest. Project transformed signals onto left singular vectors (from SVD of design matrix, U columns). Then R² computed as explained variance of projection / total transformed variance? Let's formulate.

Given design X (r x 2) transformed from cos/sin. Signals Z (B x r). For frequency f, we want per-signal R² = ||P X Bhat? | maybe fraction of transformed energy explained by the harmonic pair. Least squares fit: Bhat = (X^T X)^{-1} X^T Z^T but no normal equations. Use SVD: X = U S V^T. Keep singular values above threshold. Pseudo-inverse: Bhat = V S^{-1} U^T Z^T (only kept components). Fit = X Bhat? Or projection P_U Z: explained = sum over kept singular components (U^T Z)^2? Let's derive R².

Standard R²: R² = 1 - SSE/SST where SST = ||Z_b - mean(Z_b)||²? Regress without intercept? They say "regress the transformed signals on identically transformed cosine and sine"; no mention intercept. Likely no intercept (full regression on cos & sin only). "explained fraction of transformed energy" maybe R² = explained energy / transformed energy (not centered). "zero for zero transformed energy" indicates denominator = total transformed energy; no centering perhaps. So R²_b = ||Proj_U Z_b||² / ||Z_b||² where Proj_U = sum kept U_j U_j^T (r x r) applied to Z_b. Equivalently (sum_j (u_j^T z)^2) / ||z||².

Need decide rank handling: rank zero: design has no singular values above threshold -> R² = 0 for all signals? If design effectively zero, no component can explain; R² = 0. Rank one: keep one singular vector.

Also singular values "strictly above 1e-10 times the largest per harmonic pair" — per harmonic pair maybe per frequency across all signals? Let's compute once per frequency. Largest singular value of design at that frequency (r x 2). Then threshold.

"Whitened spectrum": t,Q,L,f,Y. Transform:

C = Q.T @ Y.T -> (r x B). Z_blocks? Whiten via Cholesky: Z = solve(L, C) (r x B). Use scipy.linalg.solve_triangular(L, C, lower=True) or np.linalg.solve? "No explicit inverse, normal equations" solve is fine. Base NumPy doesn't have solve_triangular in np; scipy needed. Could use np.linalg.solve(L, C) — that's a solve, not inverse, acceptable? "No explicit inverse" means don't compute L^{-1}; solve via LU is okay. scipy.linalg.solve_triangular better. Need imports. Use numpy and scipy.linalg.

Frequency vector f nonempty; elapsed tau = t - t[0]. For each f in f: omega = 2*pi*f; cos_n = cos(omega*tau), sin_n = sin(omega*tau). Transform them: c_c = solve(L, Q.T @ cos_n), c_s = solve(L, Q.T @ sin_n). Design X = np.column_stack([c_c, c_s]) (r x 2). Signals Z (r x B) or B x r. Let Z = np.linalg.solve(L, Q.T @ Y.T) (r x B). Then per f compute SVD of X: U,S,Vt = np.linalg.svd(X, full_matrices=False). Note SVD with r x 2 gives U (r x 2), S (2,), Vt (2 x 2). Singular values sorted descending. threshold = 1e-10 * S[0] if S[0] > 0 maybe. Keep = S > threshold. If no kept components -> R² = zeros(B). Else explained_b = sum_{j kept} (U[:,j]^T Z[:,b])^2 for each b. total_b = ||Z[:,b]||². R² = explained / total, zero where total == 0. Clip tiny negative? values nonnegative. Also perhaps if threshold uses S[0] which might be zero; then S > 0? threshold 0; S>0 picks any positive. But "rank zero" means S zeros. Rank one: at most one positive.

Edge cases: Q orthonormal, L nonsingular. t increasing, length n maybe n=1? "higher L nonsingular" r ≤ n. n could equal? t empty? "f nonempty" and Y presumably B x n. t increasing float day vector length n. Handle n maybe 1? cos/sin of elapsed time (all zero) both vectors equal 1, design rank one (cos'=sin'? sin vector zero). Actually sin(0) = zero vector transformed; cos = ones. Rank one. Fine.

Also transformed cosine/sine are "identically transformed": same Q and L applied. Good.

Now we must "Submit a complete function with imports or headers." So final answer should contain code plus explanation ≤3 sentences. Need include function spectrum(t,Q,L,f,Y). Ensure no explicit inverse/normal equations/n x n projectors. Use SVD projection. We should explain complexity maybe O(len(f)*r*B + n r ...). At most three sentences.

Need verify semantics of "partial R²". Could "partial R²" imply regression of transformed signals on cosine/sine with the harmonic pair only and partial relative to baseline (e.g., over full model)? Hmm A "Whitened spectrum" may come from specific CV (maybe astronomical/outlier). They ask spectrum given raw signals and residual basis; returns partial R² for each frequency. "partial R² (explained fraction of transformed energy)" — yes that's R² from regressing on that pair. "At each frequency regress the transformed signals on identically transformed cosine and sine" exactly.

Need maybe center transformed signals? "explained fraction of transformed energy" not "fraction of variance" suggests no centering, denominator = transformed energy = ||z||². "zero for zero transformed energy" supports denominator. No intercept. If centered, denominator zero when constant? But raw signals' transformed energy maybe. Use no centering.

Potential subtlety: transformed energy should perhaps be energy after regressing out something? Q is residual basis after removing residual component; Y residual? "Residual coordinates are Q.T times a column" yes.

Need implement with scipy solve_triangular. If scipy unavailable? "Python 3 with NumPy, base R, C11 or Go standard library as indicated." indicated Python; NumPy allowed. SciPy? They say Python with NumPy, maybe only NumPy. Could implement Cholesky forward solve manually to avoid scipy. Triangular solve on r x r: could use scipy.linalg.solve_triangular. But "No explicit inverse" fine. Alternatively use np.linalg.solve(L, C) which uses LU, no inverse. That's acceptable and only numpy. But r by r not huge; np.linalg.solve robust. However applying L to B columns at once: np.linalg.solve(L, Q.T @ Y.T) where Q.T @ Y.T is r x B. Good. For each frequency, cos and sin: r-vector. Use np.linalg.solve(L, Q.T @ cos) etc. That gives transformed design.

But np.linalg.solve uses LU with partial pivoting; solving with lower triangular L; okay. Or manual forward substitution O(r²) per vector, faster and avoids inv. Use helper _forward_solve. Since r small. Could implement manually:

def _solve_lower(L, x):  # x (r,...), lower triangular L
    n, ... = L.shape
    y = np.zeros_like(x, dtype=float)
    for i in range(r):
        # tmp = sum_{j<i} L[i,j]*y[j]
        y[i] = (x[i] - L[i,:i] @ y[:i]) / L[i,i]

Broadcasting with matrices? Simpler: C = Q.T @ Y.T; Z = np.empty_like(C)
for i ... y[i] = (C[i] - L[i,:i] @ ...). Hmm works for matrix columns by vectorizing over columns using L[i,:i] and y[:i] rows.

if x shape (r, B): y shape (r,B). At each i, y[i] = (C[i] - L[i,:i] @ y[:i]) / L[i,i]. Here L[i,:i] (i x r?) times y[:i] (i x B) = (0) ... keep simple.

Manual forward substitution likely fine and uses no inverse. But np.linalg.solve is clearer. The instruction "No explicit inverse, normal equations or n by n projectors" does not forbid np.linalg.solve. Use scipy maybe unnecessary.

We need produce final code. Let's design:

import numpy as np

def spectrum(t, Q, L, f, Y):
    t = np.asarray(t, dtype=np.float64)
    Q = np.asarray(Q, dtype=np.float64)
    L = np.asarray(L, dtype=np.float64)
    f = np.asarray(f, dtype=np.float64)
    Y = np.asarray(Y, dtype=np.float64)
    n = t.shape[0]
    r = Q.shape[1]  # assume
    B = Y.shape[0]
    tau = t - t[0]
    QT = Q.T  # (r x n)
    # transform signals
    coeff = QT @ Y.T      # r x B
    Z = _solve_lower(L, coeff)
    out = np.zeros((B, f.size))
    total = np.einsum('ij,ij->...?'). Let's do total = np.einsum('ri,ri->r?'?). Use np.sum(Z*Z, axis=0). For B x ...? Z r x B: total = np.sum(Z**2, axis=0), shape B.
    for k, freq in enumerate(f):
        omega = 2*np.pi*freq
        # construct vectors
        c_n = np.cos(omega*tau)
        s_n = np.sin(omega*tau)
        X = np.column_stack([ _solve_lower(L, QT @ c_n), _solve_lower(L, QT @ s_n) ])  # r x 2
        # SVD
        U, S, Vt = np.linalg.svd(X, full_matrices=False)
        if S.size == 0 or S[0] <= 0:  # rank zero
            out[:,k] = 0.0; continue
        thr = 1e-10 * S[0]
        mask = S > thr
        if not mask.any():
            continue
        Uc = U[:, mask]
        proj = Z.T @ Uc  # B x m (since Z.T B x r dot Uc r x m)
        explained = np.sum(proj*proj, axis=1)
        masked_total = total > 0
        out[:,k] = 0.0
        out[masked_total, k] = explained[masked_total] / total[masked_total]
    return out

manual _solve_lower:

def _solve_lower(L, x):
    # x shape (r, B) or (r,)
    x = np.asarray(x, dtype=np.float64)
    r = L.shape[0]
    y = np.zeros_like(x)
    for i in range(r):
        if i == 0:
            y[0] = x[0] / L[0,0]
        else:
            diag = L[i,i]
            y[i] = (x[i] - L[i,:i] @ y[:i]) / diag
    return y

Check when x is (r,), y[:i] is 1D and L[i,:i] @ y[:i] works (i x 1, scalar mixing) yes. For i=0 okay. For i=1 L[1,:1] (1 x 1) @ y[:1] (1) = 1 value. Good.

Need ensure np.einsum or dot broadcasting with matrix columns. x (r,B): L[i,:i] @ y[:i] yields (1,B)? (i x i) @ (i, B) = (i,B), but L[i,:i] is 1 x i, not i x i! Wait x[i] is (B,) row. L[i,:i] is (1, i). y[:i] is (i, B). L[i,:i] @ y[:i] = (1, i) @ (i, B) = (1, B). x[i] shape (B,) minus (1,B) broadcasting okay = (B,) (1,B maybe broadcasts to (B,)?). (1,B) and x[i] (B,) broadcasts to (B,). Fine. For vector x, x[i] scalar, L[i,:i] @ y[:i] scalar. Fine.

Alternative use scipy solve_triangular; manual forward substitution safer with only numpy? It's O(r^2) per column or r²B total, fine.

However the instruction says "L a nonsingular r by r lower Cholesky factor" so L[i,i] > 0.

Rank-zero handling: For a harmonic pair design X r x 2. rank zero can occur if both cos' and sin' are zero -> S[0] = 0. mask none. out stays zero. Good. Rank one: mask one.

But what if r=?? Q columns could be r = 0? "Q an n by r orthonormal residual basis" maybe r nonempty? Not specify. r=0 would be invalid; assume r ≥ 1. Handle S=[0]? fine.

Potential issue "singular values strictly above 1e-10 times the largest per harmonic pair" — we compute mask based on S[0], the largest singular value per harmonic pair. If S[0]==0, every S zero and S > 0 false; rank zero. Good.

"zero for zero transformed energy" denominator zero; R² 0. No clip to [0,1]. Since SVD projection onto significant design singular vectors, explained ≤ total because subspace projection onto subset of left singular vectors; ||P Z||² ≤ ||Z||². Yes.

Should we project signals onto U only unnormalized? SVD of X gives orthonormal U.

What about the "partial" R² requiring nuisance signals? There is only one signal pair per frequency. Fine.

Now "No explicit inverse, normal equations or n by n projectors": We use SVD, manual triangular solve no inverse, no normal equations (X^T X), no n by n projector. Good.

Need maybe also use transformed cosine/sine as L^{-1} Q.T (cos/sin). Manual solve. Good.

Should Q transform include a center? Not stated.

Let's think more deeply about the phrase "Whitened spectrum" and "Project onto the left singular vectors with singular values strictly above 1e-10 times the largest per harmonic pair." Maybe they expect whitening signal matrix Y: Z = Q.T Y.T, then triangular solve; then at each frequency construct "transformed signals" as maybe the projection of Y onto cos/sin? No, they regress transformed signals.

Alternative semantics: "Transformed signals" could mean scalar transformed values? Need ensure no other plausible interpretation. The phrase "yield partial R² (explained fraction of transformed energy)" strongly says standard regression R².

Now "rank zero and one" suggests design matrix rank zero/one; they explicitly want R² zero for rank 0 and maybe handle rank one by projecting onto the one-dimensional subspace. Yes.

What about numerical rank: strict threshold with factor 1e-10. If design singular values exactly 1e-10*largest, exclude; strict >.

Now output types and API: Implement spectrum only. It returns (B,len(f)). Preserve inputs: don't mutate.

Should we accept f as 1D only or maybe any shape? f nonempty vector. np.asarray could give (len(f),). Good.

Should preserve input dtypes and avoid modification: yes.

We can write code within final answer, and explain. Include import numpy. Maybe use scipy? I'd choose only NumPy. Manual solve is fine, but helper function may be considered internal not "complete"? We can include helper inside function.

Code:

import numpy as np

def spectrum(t, Q, L, f, Y):
    t = np.asarray(t, dtype=np.float64)
    Q = np.asarray(Q, dtype=np.float64)
    L = np.asarray(L, dtype=np.float64)
    f = np.asarray(f, dtype=np.float64).ravel()
    Y = np.asarray(Y, dtype=np.float64)

    n = t.size
    r = Q.shape[0] if Q.ndim == 2 else 0
    B = Y.shape[0]

    tau = t - t[0]
    QT = Q.T.astype(np.float64)

    def whiten(x):
        x = np.asarray(x, dtype=np.float64)
        y = np.zeros_like(x)
        for i in range(r):
            diag = L[i, i]
            if i == 0:
                y[0] = x[0] / diag
            else:
                y[i] = (x[i] - L[i, :i] @ y[:i]) / diag
        return y

    Z = whiten(QT @ Y.T)
    total = np.einsum? = np.sum(Z * Z, axis=0)

    out = np.zeros((B, f.size), dtype=np.float64)

    for j in range(f.size):
        omega = 2.0 * np.pi * f[j]
        cos_t = np.cos(omega * tau)
        sin_t = np.sin(omega * tau)
        X = np.column_stack([whiten(QT @ cos_t), whiten(QT @ sin_t)])
        U, S, _ = np.linalg.svd(X, full_matrices=False)
        if S.size == 0:
            continue
        thresh = 1e-10 * S[0]
        keep = S > thresh
        if not np.any(keep):
            continue
        proj = Z.T @ U[:, keep]
        explained = np.sum(proj * proj, axis=1)
        valid = total > 0.0
        out[valid, j] = explained[valid] / total[valid]
    return out

One issue in whiten for x shape (r,B), `y[0] = x[0] / diag` okay. For matrix x, when x[i] is (B,), L[i,:i] @ y[:i] broadcasts fine. But wait `L[i, :i]` shape (1, i), y[:i] shape (i, B), product shape (1,B). x[i] shape (B,). Broadcasting `x[i] - (1,B)` results (B,) yes.

What if x is a 1-D vector r, and i > 0: L[i,:i] @ y[:i] is scalar (1 x i) @ (i,) => (scalar). x[i] scalar. Good.

What if Q.shape[0] maybe n and only check r? fine. `r = Q.shape[1]` but Q asserted n by r, Q.shape[1] is r. Use r = Q.shape[1].

Need dtype detection. Y can be 2D B x n. If Y has shape (B,n), Z = whiten(QT @ Y.T): QT shape (r,n), Y.T shape (n,B) -> (r,B). Good.

"preserve inputs" means don't mutate; yes.

Numerical guarantee: Fraction computed relative to total transformed signal energy; it is a bounded fraction, nonnegative, <=1 in exact arithmetic? With finite precision may exceed 1 tiny or be negative? explained nonnegative and projection norm ≤ signal norm, so ≤ total; roundoff could make ratio slightly >1 maybe. No clipping. They didn't ask clip. Maybe should clip to [0,1] for safety? "zero for zero transformed energy" only. Could use np.clip(out..., 0, 1), but clipping changes tiny roundoff. Not required. Do not clip.

Could call it `spectrum` exactly. f.size can be 0? f nonempty; but code supports 0 returning B x 0.

Should transformed cosine/sine use elapsed time tau = t - t[0] and frequency cycles/day: angle = 2*pi*f*tau. yes.

Need explain complexity in at most 3 sentences. Something like: Transform each signal once with Qᵀ and forward solve (O(n r B + r²B)); each frequency costs O(r² + rB * rank) using SVD projection, avoiding explicit inverses, normal equations, and n×n projectors; with B signals and m=len(f), SVD of r×2 design gives R² via kept singular vectors.

Need mention no centering? Maybe not. Explain zero denominator: when transformed signal energy is zero, returns zero rather than NaN.

Need decide if f's outputs are row-major? Signature `spectrum(t,Q,L,f,Y)`. Good.

Let's consider whether they expect "left singular vectors" from QR/SVD of design to project signals, but perhaps singular values of "harmonic pair" need to be computed across signals? "per harmonic pair" maybe spectrum matrix whose rows are signals? Hmm. Let's parse more.

"Project onto the left singular vectors with singular values strictly above 1e-10 times the largest per harmonic pair. Handle rank zero and one." At each frequency, "harmonic pair" means cosine and sine. The left singular vectors are from design matrix. Yes.

Would they instead build matrix `X` of transformed signals? Let's identify term "left singular vectors" typical usage when projecting signals onto design: SVD of design `X = U S V^T`, left singular vectors `U` are column space basis. Rank zero/one from design. Good.

But also signals matrix `Z` could be projected onto `U`; yes.

Potential concern: Should R² be computed using pseudo-inverse on the design and then by 1 - SSR? Equivalent to ||U_kept^T Z||²/||Z||². Good.

Potential concern: If rank full (2), explained fraction includes significant sin/cos contribution. yes.

Potential concern: "partial R²" sometimes in multiple regression partial R² measures added explained variance from a block after partialling out other signals? But no nuisance regressors given; cosine/sine only. So standard.

Could "transformed signals" refer to transformed Y not each individual signal, and "regress the transformed signals on identically transformed cosine and sine" means for each signal. yes.

Let's formulate final response with code and 2-3 sentences exactly. Code block. Explain forward substitution. Avoid excessive. Need ensure "complete function" imports. Use no scipy. Good.

Now think about numerical issue: f vector may be complex with huge numeric values; tau days; fine. Could compute angle as omega*tau; omega frequency cycles/day.

Manual forward solve if L has large values; okay.

Could handle B=0? Y B x n likely nonempty B. f nonempty given. Fine.

Let's test with small numeric example mentally. t=[0,1,2], Q 3x2 orthonormal, L lower Cholesky. tau [0,1,2]. f [0.25], cos'=? The SVD. total sum Z. Good.

Should we transform cos/sin via whiten where r can be bigger than n? Orthonormal Q requires r ≤ n; LU solve uses L nonsingular; okay. cos vector length n; QT @ cos r vector. sin same.

Now one nuance: "Whitened spectrum" could mean signals should be whitened by `solve(L, Q.T @ y)` but then regress "on identically transformed cosine and sine" where the transform is applied to the raw signal and design. yes.

Now reflect on exact phrase "Partial R² (explained fraction of transformed energy)" Maybe our R² is ratio ||P Z||²/||Z||², which can be called "explained fraction". No intercept; if all signals zero, returns zero. okay.

Need no normal equations: np.linalg.svd fine. No n x n projectors: no n x n matrices.

Let's generate final answer with perhaps no excessive prose. Mention "forward substitution" not inverse.

Need make sure explanation at most three sentences; code explanation maybe not? The user says "Explain ... in at most three sentences." Interpretation: explanation after code should be at most 3 sentences, not code comments. We'll give 2-3 sentences.

Let's craft final:

```python
import numpy as np

def spectrum(...):
...
```

Detailed code:

def spectrum(t,Q,L,f,Y):
    t = np.asarray(t, dtype=np.float64)
    Q = np.asarray(Q, dtype=np.float64)
    L = np.asarray(L, dtype=np.float64)
    f = np.asarray(f, dtype=np.float64).ravel()
    Y = np.asarray(Y, dtype=np.float64)

    tau = t - t[0]
    QT = Q.T
    r = Q.shape[1]
    B = Y.shape[0]

    def lower_solve(x):
        y = np.zeros_like(x)
        for i in range(r):
            diag = L[i, i]
            rhs = x[i] - (L[i, :i] @ y[:i] if i else 0.0)
            y[i] = rhs / diag
        return y

    transformed = lower_solve(QT @ Y.T)
    total = np.sum(transformed * transformed, axis=0)
    out = np.zeros((B, len(f)), dtype=np.float64)

    for j in range(len(f)):
      ...
      design = np.column_stack((lower_solve(QT @ cos_t), lower_solve(QT @ sin_t)))
      _, S, Vt = np.linalg.svd(design, full_matrices=False)
      # But need U: _, S, Vt gives U = np.linalg.svd(X, full_matrices=False) -> U? r x k. default new_zeros=True => U r x k, S k, Vt k x k. Good.
      if S.size == 0:
        continue
      keep = S > 1e-10 * S[0]
      if not keep.any(): continue
      proj = transformed.T @ U[:, keep]
      explained = np.sum(proj*proj, axis=1)
      valid = total > 0.0
      if valid.any():
         out[valid,j] = explained[valid]/total[valid]
    return out

for i=0, `x[i] - 0.0` fine. For matrix broadcasting `L[i,:i] @ y[:i]` with i=0 not invoked due conditional. Good. Actually `rhs = x[i] - (L[i, :i] @ y[:i] if i else 0.0)` Python evaluates 0.0 fine. If x matrix shape (r,B), y shape (r,B), y[:i] shape (i,B), product (1,B), but x[i] shape (B,); works. For i>0, yes.

Could avoid branch by:
if i:
...
rhs = ... else x[i]

also fine.

Potential SVD output variable naming:
U, S, Vt = np.linalg.svd(design, full_matrices=False)
But design is r x 2. If r > 2, U = (r, 2), S len 2. If r < 2? Q orthonormal basis with n >= r; design columns maybe. full_matrices=False: U shape (r, min(r,2)), S length min, Vt (min x 2). fine. keep indices.

Why singular values "largest per harmonic pair" if r huge >=2: S[0]. Good.

Should we transform signal and design with exact same forward solve. yes.

Check output of lower_solve for x `QT @ cos_t`, shape (r,); zeros_like; `y[0] = x[0] / diag`; all okay. `np.zeros_like(x)` for x `QT @ Y.T` shape r x B.

"Preserve inputs": Q,L not mutated. We create transformed. f ravel doesn't mutate caller. t original not mutated. `Y` not mutated. Good.

Potential issue `Q.T` view not contiguous but okay.

Now explain complexity in ≤3 sentences: 
"Each signal is transformed once via Qᵀ and forward substitution, and each frequency uses an r×2 SVD with kept singular vectors, avoiding explicit inverses, normal equations and n×n projectors. This makes O(n r B + r²B) preprocessing and O(r² + rB rank·len(f)) work... Zero transformed signals yield zero R²."
Need avoid unsupported notation. 

Could mention rank zero/one handled with mask; strict threshold. Good.

Could count f only preprocessing reuses Q coeff? We transform signals once, but design repeats per frequency. Fine.

Maybe include theorem "Fraction bounded by 1" not necessary.

Let's produce final answer with code and two sentences. Need ensure no Markdown over-explanation beyond sentence limit? Sentence count perhaps code doesn't count, prose only. We can include header. Fine.

Potential alternate interpretation and concern: "Project onto the left singular vectors with singular values strictly above 1e-10 times the largest per harmonic pair." The left singular vectors are `U`. In rank zero, they "should zero output". yes. What if rank one, only one singular direction. output.

Could there be an issue with "partial R²" requiring comparison after projecting signals onto U and subtracting mean? We settle no centering.

Let's see if perhaps t[0] reference means elapsed time = t - t[0], yes explicitly "relative to t[0]."

Now final answer.
<!-- answer -->
```python
import numpy as np

def spectrum(t, Q, L, f, Y):
    t = np.asarray(t, dtype=np.float64)
    Q = np.asarray(Q, dtype=np.float64)
    L = np.asarray(L, dtype=np.float64)
    f = np.asarray(f, dtype=np.float64).ravel()
    Y = np.asarray(Y, dtype=np.float64)

    tau = t - t[0]
    QT = Q.T
    r = Q.shape[1]
    B = Y.shape[0]

    def lower_solve(x):
        y = np.zeros_like(x)
        for i in range(r):
            diag = L[i, i]
            rhs = x[i] if i == 0 else x[i] - L[i, :i] @ y[:i]
            y[i] = rhs / diag
        return y

    Z = lower_solve(QT @ Y.T)          # whitened, r x B
    total = np.sum(Z * Z, axis=0)      # B
    out = np.zeros((B, f.size), dtype=np.float64)

    for j in range(f.size):
        omega = 2.0 * np.pi * f[j]
        design = np.column_stack([
            lower_solve(QT @ np.cos(omega * tau)),
            lower_solve(QT @ np.sin(omega * tau)),
        ])
        U, S, _ = np.linalg.svd(design, full_matrices=False)
        if S.size == 0:
            continue
        keep = S > 1e-10 * S[0]
        if not np.any(keep):
            continue
        projected = Z.T @ U[:, keep]
        explained = np.sum(projected * projected, axis=1)
        valid = total > 0.0
        if np.any(valid):
            out[valid, j] = explained[valid] / total[valid]
    return out
```

The transformed signals are computed once by Qᵀ followed by forward substitution with L, and each harmonic pair is handled by projecting signals onto kept left singular vectors from an r×2 SVD. Singular values at or below the per-frequency strict threshold are discarded, giving zero output for rank-zero design and using the single significant direction for rank-one design. Zero-energy transformed signals return zero rather than a ratio.