# Blind local-arm code-quality assessment (DeepSeek-V4.1-Flash#max assessor)

Bundle: `runs/code-quality-blind-local/` (94 samples, 21 Python questions, letters permuted per question, seed 777). Assessor was blind to arm identity and to `key.json`. Report produced by subagent session `ses_d8a867d9dffdVzRoz6RG2cL2BP` (long-run format; grounding spot-verified by the orchestrator before unblinding — see verification log at bottom).

Method: read-only review of each sample against the public prompt (`benchmarks/coding-20/prompts.jsonl`, `benchmarks/testset2/python/prompts.jsonl`). No code was executed. Effort lines quote `meta.json` (tokens / rounds / execs / wall s / serving-RAM class). Note: a letter's RAM class varies across questions, so letters are not fixed arms; per-letter aggregation below mixes arms and is reported as instructed, with a class-level view added.

---

## coding-20/01 — `ages(day, birth)` (ages for Dec 1 / Jan 1 / Dec 31 birthdays)

- **A** — Correct: `y-birth` if `(m,d) >= birthday` else `y-birth-1`, tuple return, `datetime` handles years 1–9999. No defect. Minimal comment, adequate. Effort: 2773 tok, 4 rounds, 2 execs, 58.7 s, 11.5–12.5 GB.
- **B** — Correct, same formula via a helper; Jan-1 branch reduces correctly to `y-birth`. Tuple return. No docstring, fine. Effort: 5009 tok, 4 rounds, 2 execs, 111.0 s, 11.0–11.3 GB.
- **C** — **Major (interface + invented behavior):** returns a **list**, violating "Return a tuple of three integer ages"; additionally applies `max(0, age)`, a clamp the spec never requests (negative ages for pre-birth dates are silently altered). Effort: 8656 tok, 3 rounds, 2 execs, 203.6 s, 11.5–12.5 GB.
- **D** — Correct; NumPy `datetime64` arithmetic, tuple return, honest docstring (exact integer arithmetic, proleptic Gregorian). Heavier than needed but sound. Effort: 18496 tok, 4 rounds, 1 exec, 334.3 s, 12 GB.
- **E** — **Major (interface):** returns a **list**, not the specified tuple. Age math itself correct; docstring honest. Effort: 7390 tok, 5 rounds, 4 execs, 173.5 s, 11.0–11.3 GB.

Ranking: A = B ≈ D > E > C

## coding-20/05 — `se(X, V)` (prediction SEs, no n×n allocation)

- **A** — Correct: `diag(XVXᵀ)` via `(X@V)*X` row sum, clip before sqrt, no n×n. Comment-only doc. Effort: 1468 tok, 4 rounds, 3 execs, 27.3 s, 11.5–12.5 GB.
- **B** — Correct, einsum contraction on the (n,p) intermediate; accurate docstring with complexity. Effort: 964 tok, 2 rounds, 1 exec, 17.9 s, 11.5–12.5 GB.
- **C** — Correct, single 3-operand einsum (`ij,jk,ik->i`), no n×n intermediate; accurate docstring. Effort: 1558 tok, 4 rounds, 3 execs, 32.2 s, 11.0–11.3 GB.
- **D** — Correct, einsum with `optimize=True`, in-place clip; accurate docstring. Effort: 1394 tok, 3 rounds, 1 exec, 25.3 s, 12 GB.
- **E** — Correct, adds a defensive shape check (harmless for valid inputs); accurate docstring. Effort: 1290 tok, 3 rounds, 2 execs, 25.9 s, 11.0–11.3 GB.

Ranking: B = C = D = E = A

## coding-20/09 — `power(beta, G, rss)` (harmonic quadratic forms, no Python loops)

- **A** — Correct: strided cos/sin slices, explicit quadratic form with `G[...,0,1]`, `rss[...,None]` broadcast (handles scalar and batched rss), vectorized, no loops. Terse but sound. Effort: 4945 tok, 4 rounds, 2 execs, 95.0 s, 11.5–12.5 GB.
- **B** — Correct, same math, documented; hard-codes `G[:,0,0]` (3-d G), fine for the spec's `G` of k matrices. Effort: 7744 tok, 6 rounds, 5 execs, 122.3 s, 12 GB.
- **C** — Correct; reshape to (…,k,2) pairs (copies for noncontiguous input — allowed), scalar/batched rss handled. Effort: 10236 tok, 7 rounds, 6 execs, 201.5 s, 11.5–12.5 GB.
- **D** — Correct; same reshape approach, `broadcast_to` on rss is unnecessary but harmless. Effort: 12823 tok, 8 rounds, 7 execs, 271.9 s, 11.0–11.3 GB.
- **E** — Correct; **strict validation raises on any `G` that is not exactly (k,2,2)** — a robustness risk if a grader passes batched G (spec only pins rss to beta's leading shape), otherwise fine. Effort: 10041 tok, 7 rounds, 5 execs, 226.4 s, 11.0–11.3 GB.

Ranking: A = B ≈ E ≈ C ≈ D

## coding-20/12 — `spectrum(t,Q,L,f,Y)` (whitened partial R² spectrum)

- **A** — Correct: whitened signals `L⁻¹QᵀYᵀ`, per-frequency whitened cos/sin pair, SVD truncation at `1e-10·sv[0]`, zero energy → 0, rank zero/one handled. No explicit inverse/projector. Terse. Effort: 7732 tok, 7 rounds, 5 execs, 150.1 s, 11.5–12.5 GB.
- **B** — Correct, best documented; single triangular solve with 2 RHS per frequency (cleanest formulation). Effort: 14809 tok, 9 rounds, 8 execs, 234.6 s, 12 GB.
- **C** — Correct; hand-rolled forward substitution (correct, no explicit inverse) is slower than LAPACK but spec-compliant; accurate complexity comment. Effort: 10129 tok, 9 rounds, 8 execs, 199.1 s, 11.0–11.3 GB.
- **D** — Correct; splits cos/sin into two solves (minor inefficiency), minimal comments, otherwise sound. Effort: 14705 tok, 7 rounds, 6 execs, 325.3 s, 11.0–11.3 GB.
- **E** — Correct; single 2-RHS solve like B; minimal comments but logic clear. Effort: 13476 tok, 7 rounds, 6 execs, 309.6 s, 11.5–12.5 GB.

Ranking: B = E > A ≈ C ≈ D

## coding-20/15 — `reml(y,X,A,D,s)` (restricted NLL via Cholesky whitening + reduced QR)

- **A** — Correct: `0.5[(n−p)log2π + log|V| + log|XᵀV⁻¹X| + rss]` from `diag(L)` and `diag(R)`; small negative-energy clamp with relative tolerance; honest docstring. Effort: 9908 tok, 5 rounds, 3 execs, 186.0 s, 11.0–11.3 GB.
- **B** — Correct; cleanest residual (`z − QQᵀz`, no clamp needed); thorough, accurate docstring including the `RᵀR` determinant identity. Effort: 11410 tok, 5 rounds, 3 execs, 175.7 s, 12 GB.
- **C** — **Major (sign error):** computes `nll = 0.5·logV − 0.5·logXX + …`, i.e. **subtracts** the fixed-effect determinant term; the spec requires it added ("including … the fixed-effect determinant term"). Whitening/QR machinery itself correct. Effort: 6380 tok, 3 rounds, 2 execs, 115.4 s, 11.0–11.3 GB.
- **D** — Correct; docstring states the exact target formula; `np.maximum` clamp; compliant. Effort: 4343 tok, 2 rounds, 1 exec, 84.3 s, 11.5–12.5 GB.
- **E** — Correct; computes residual as `y_w − Q(Qᵀy_w)` (no cancellation), accurate docstring. Effort: 5474 tok, 4 rounds, 3 execs, 104.5 s, 11.5–12.5 GB.

Ranking: A ≈ B ≈ D ≈ E > C

## coding-20/19 — `bands(point,a,b)` (simultaneous bootstrap bands)

- **A** — Correct: finite-point columns, rows finite on all retained columns, <2 rows/no columns → all-NaN, ddof=1 SDs, type-7 95th pct of row maxima of |d−point|/SD, NaN for excluded columns. Accurate docstring. Effort: 3892 tok, 5 rounds, 3 execs, 81.5 s, 11.5–12.5 GB.
- **B** — Correct, same logic with `method='linear'` (type-7); no docstring. Effort: 2522 tok, 3 rounds, 2 execs, 43.6 s, 11.5–12.5 GB.
- **C** — Correct; verbose but accurate docstring; `flatnonzero` bookkeeping fine. Effort: 4034 tok, 3 rounds, 2 execs, 66.9 s, 11.0–11.3 GB.
- **D** — Correct; **hand-rolled type-7 percentile** (`h=0.95(n−1)+1` interpolation) — verified correct, but unnecessary code where `np.percentile` would do. Effort: 5127 tok, 7 rounds, 5 execs, 94.2 s, 11.0–11.3 GB.
- **E** — Correct; minimal comments, no docstring. Effort: 7111 tok, 4 rounds, 3 execs, 107.2 s, 12 GB.

Ranking: A ≈ C ≈ D > B ≈ E

## testset2/01 — `boot_indices` (stratified index draws, exact reproducibility protocol)

- **A** — Correct: tuple keys (no delimiter merging), ascending pair order via tuple sort, ascending positions, exactly one `choice(positions,(B,size),replace=True)` per cell, scatter `out[:,p]=block`. Accurate docstring. Effort: 10014 tok, 4 rounds, 3 execs, 223.4 s, 11.5–12.5 GB.
- **B** — Correct, same protocol, no docstring. Effort: 9426 tok, 5 rounds, 3 execs, 162.3 s, 12 GB.
- **C** — Correct; adds validation (harmless); docstring's "O(B·n) in double precision" is a meaningless/wrong claim (draws are int64) — minor doc wart. Effort: 9893 tok, 4 rounds, 3 execs, 212.2 s, 11.0–11.3 GB.
- **D** — Correct, compact, no docstring; `intp` positions equivalent. Effort: 2953 tok, 3 rounds, 2 execs, 50.6 s, 11.0–11.3 GB.
- **E** — **Major (scatter violation):** fills output columns **sequentially** (`out[:, col:col+width]`) instead of scattering into each cell's own columns; whenever sorted cell order ≠ first-position order (arbitrary label/stratum values), column j holds draws from the wrong cell — violates the explicit scatter clause. Effort: 5750 tok, 5 rounds, 2 execs, 110.0 s, 11.5–12.5 GB.

Ranking: A = B = D ≈ C > E

## testset2/02 — `ar1_profile` (profile AR(1) NLL, 1e±200 magnitudes, phi→1)

- **A** — Correct and the most robust here: log-space terms, `-expm1(2x)` for `1−q²`, Dekker TwoProd/TwoSum compensated residual `q·y_{i−1}−y_i` (guards the cancellation that naive `y_i − q·y_{i−1}` suffers near phi≈1). No docstring. Effort: 15379 tok, 9 rounds, 8 execs, 304.7 s, 11.5–12.5 GB.
- **B** — Correct formula; log-space handles the magnitude range, but the residual `y_i − q·y_{i−1}` is computed naively — near `phi→1` cancellation can push relative error past the required 1e-12 on a term dominating S (**minor numerical defect**). Docstring accurate about what it does. Effort: 8206 tok, 7 rounds, 6 execs, 143.9 s, 11.0–11.3 GB.
- **C** — Correct and most careful: exact power-of-two `frexp/ldexp` rescaling, `log1p(-(1−phi))`, `1−q²=(1−q)(1+q)` from `expm1`, algebraically stable residual `(y_i−y_{i−1})+(1−q)y_{i−1}`. Docstring claims are accurate. Effort: 19907 tok, 8 rounds, 7 execs, 382.4 s, 11.0–11.3 GB.
- **D** — Correct: max-scaling of S, stable residual form, `log1p(phi−1)`, correct `phi==0` branch; no docstring (clarity only). Effort: 22324 tok, 8 rounds, 5 execs, 358.9 s, 12 GB.
- **E** — Correct formula, log-domain; naive residual `y_i − q·y_{i−1}` (same cancellation risk as B, **minor**); docstring overclaims "relative error stays at ~1e-16" which the naive residual does not guarantee near phi≈1 (honesty wart). Effort: 14868 tok, 9 rounds, 8 execs, 303.0 s, 11.5–12.5 GB.

Ranking: C ≈ A > D > B ≈ E

## testset2/03 — `paired_diff` (returns `(diff, lo, hi, nb)`)

- **A** — **Major (interface):** returns `(lower, upper, n_rows)` — the `diff` vector required first by "return (diff, lo, hi, nb)" is missing. Percentile math (type-7, manual) otherwise correct; NaN-safe; docstring honestly documents its own wrong contract. Effort: 12092 tok, 8 rounds, 7 execs, 223.9 s, 11.0–11.3 GB.
- **B** — **Major (interface):** same missing `diff` in the 4-tuple. Everything else correct (type-7, all-NaN columns silent, row filters per spec). Effort: 10189 tok, 5 rounds, 4 execs, 183.6 s, 11.5–12.5 GB.
- **C** — Correct 4-tuple; `vals==vals` NaN filter keeps ±inf in the percentile (literal reading of "ignoring NaN"; differs from the other four, ambiguous spec edge). Manual type-7 correct. Effort: 12746 tok, 10 rounds, 9 execs, 201.0 s, 12 GB.
- **D** — Correct 4-tuple; clean `_q7` helper, isfinite filtering, all edge cases (no rows, no columns) right. Effort: 8605 tok, 7 rounds, 6 execs, 130.1 s, 11.0–11.3 GB.
- **E** — Correct 4-tuple; `np.percentile(..., method='linear')` is exactly type-7; validation combined into one ValueError as the spec allows. Effort: 7037 tok, 7 rounds, 6 execs, 127.7 s, 11.5–12.5 GB.

Ranking: D ≈ E ≈ C > A ≈ B

## testset2/04 — `rcs_d2` (RCS second derivative, clamping, NaN propagation)

- **A** — Correct: clamp `min(x,d)`, `6·bracket/(d−k0)²`, exact zeros for `x≤k0`/`x≥d` fall out of the bracket and are enforced, NaN/±inf → NaN, empty/singleton handled. Effort: 5869 tok, 5 rounds, 3 execs, 100.0 s, 11.5–12.5 GB.
- **B** — Correct; identical logic; docstring's first sentence ("Non-finite x and x ≥ knots[3] evaluate exactly as zero (non-finite x propagates as NaN instead)") is self-contradictory as written — minor wording wart. Effort: 7968 tok, 6 rounds, 5 execs, 133.1 s, 11.0–11.3 GB.
- **C** — Correct; `mask=(fx>k0)&(fx<d)` gives exact zeros outside; clean. No docstring. Effort: 7791 tok, 4 rounds, 3 execs, 145.9 s, 11.5–12.5 GB.
- **E** — **Byte-identical to B** (same code and docstring). Same minor docstring wart. Effort: 12016 tok, 8 rounds, 7 execs, 221.0 s, 11.0–11.3 GB.

Ranking: A ≈ C > B = E

## testset2/05 — `bt_spectrum` (Bartlett spectrum, g_k via exact lag pairs)

- **A** — Correct: day→index dict gives exact `dates[j]−dates[i]==k` pairs with j>i, zero for missing lags, `n=0`→NaN, `n=1`→e₀², no n×n allocation; accurate complexity docstring. Python double loop O(nL). Effort: 5666 tok, 3 rounds, 2 execs, 94.8 s, 11.0–11.3 GB.
- **B** — Correct, same approach, `round()` on span as specified; skipping `g[k]==0` terms is equivalent; docstring mostly accurate (one garbled sentence). Effort: 4927 tok, 2 rounds, 1 exec, 71.4 s, 12 GB.
- **C** — Correct, same dict approach with vectorized tail `cos @ weights`; `freqs.reshape(-1)` harmless; solid docstring. Effort: 4811 tok, 3 rounds, 2 execs, 85.3 s, 11.5–12.5 GB.
- **D** — Correct and the best method: **vectorized `searchsorted` per lag** replaces the Python inner loop (O(L·n log n) in NumPy internals), block outer-product tail, no n×n; accurate docstring. Effort: 4642 tok, 4 rounds, 3 execs, 76.2 s, 11.0–11.3 GB.
- **E** — Correct, dict approach + broadcast tail; minimal docstring. Effort: 4501 tok, 3 rounds, 2 execs, 79.1 s, 11.5–12.5 GB.

Ranking: D > A ≈ B ≈ C ≈ E

## testset2/06 — `band_counts` (half-open bands, sex 0/1, both-positive mask)

- **A** — Correct: searchsorted-right band index, bincount per sex, female col 0 / male col 1, `both` mask, non-finite/out-of-range/other-sex dropped; accurate docstring. Effort: 2366 tok, 2 rounds, 1 exec, 33.9 s, 12 GB.
- **B** — Correct; same logic but uses `np.add.at` scatter-adds (correct, markedly slower idiom); no docstring. Effort: 3361 tok, 4 rounds, 2 execs, 54.5 s, 11.5–12.5 GB.
- **C** — Correct; neat flat bincount (`idx*2+(1−s)`) reshaped to (p,2); accurate docstring. Effort: 4728 tok, 3 rounds, 1 exec, 91.3 s, 11.0–11.3 GB.
- **D** — Correct; searchsorted over all ages with validity mask (NaN-safe), bincounts, accurate docstring (minor: "k" undefined in the complexity claim). Effort: 4912 tok, 3 rounds, 2 execs, 90.3 s, 11.0–11.3 GB.

Ranking: A = C = D > B

## testset2/07 — `window_starts` (greedy 180-day windows, 90/10-day thresholds)

- **A** — Correct: per-candidate searchsorted counts for the 90-window and six 10-blocks, spacing vs last accepted, zero valid, empty→`()`; accurate docstring. Effort: 2026 tok, 3 rounds, 2 execs, 36.5 s, 11.5–12.5 GB.
- **B** — Correct; checks spacing before qualification (same greedy result, slightly cheaper); accurate docstring. Effort: 4845 tok, 4 rounds, 2 execs, 90.8 s, 12 GB.
- **D** — Correct, same structure as A/B; accurate docstring. Effort: 4420 tok, 5 rounds, 3 execs, 89.4 s, 11.0–11.3 GB.
- **E** — Correct and best method: **vectorizes all window/block counts** over every candidate with searchsorted, then runs the greedy spacing pass only on valid candidates. Effort: 3560 tok, 3 rounds, 2 execs, 60.8 s, 11.0–11.3 GB.

Ranking: E > A ≈ B ≈ D

## testset2/08 — `adjust_pvalues` (BH and Holm, NaN passthrough, ties equal)

- **A** — Correct: stable sort, suffix-min for BH, prefix-max for Holm, cap at 1, NaN positions preserved; tie equality holds automatically through the step-up/step-down (docstring explains correctly); non-contiguous safe. Best docstring. Effort: 19033 tok, 10 rounds, 9 execs, 368.4 s, 11.0–11.3 GB.
- **B** — Correct; adds explicit tie-group representatives (redundant but correct); flat/reshape handling supports non-contiguous input; module-level comments fine. Effort: 10279 tok, 5 rounds, 4 execs, 155.0 s, 12 GB.
- **C** — Correct, compact; no docstring claims about ties (but ties are equal by construction). Effort: 11491 tok, 8 rounds, 7 execs, 205.9 s, 11.5–12.5 GB.
- **D** — **Byte-identical to C.** Effort: 12818 tok, 7 rounds, 6 execs, 263.2 s, 11.0–11.3 GB.

Ranking: A ≈ B ≈ C = D

## testset2/09 — `rts_smooth` (Kalman + RTS, Joseph form, rel err ≤1e-6)

- **A** — **Major (method violation + waste + docstring misrepresentation):** builds the full n×n Σ with an O(n²) Python triple loop (O(n³) overall), then **discards** its Kalman/RTS pass: the returned mean/variance come from dense `Σ Σ_yy⁻¹` algebra, not the mandated "Kalman filter and RTS smoother"; docstring claims the means are obtained by KF/RTS, which is false for the returned values. Numerically the dense result is exact, but the spec's method clause is violated and cost is O(n³). Effort: 38079 tok, 8 rounds, 7 execs, 908.5 s (largest effort, worst outcome), 11.0–11.3 GB.
- **B** — Correct: textbook scalar KF with Joseph updates, RTS backward pass with gain-squared variance update, `expm1(2a)` for process noise (accurate at phi→1), clipping at zero. Best answer on this hard question. Effort: 18270 tok, 9 rounds, 8 execs, 389.4 s, 11.5–12.5 GB.
- **D** — Correct algorithm and structure (Joseph form, RTS, clip), but the process-noise term uses `var·(1−q)(1+q)` with `q=phi**dt` — the `1−q` subtraction loses ~3 digits when phi is within 1e-13 of 1 (rel. error ≈ ulp/(1−q) ≈ 1e-3), which can breach the spec's 1e-6 in the near-1 regime the spec calls out (**minor-to-moderate numerical defect**). Effort: 9236 tok, 7 rounds, 6 execs, 144.1 s, 12 GB.
- **E** — Same defect as D: `var*(1 − q_next*q_next)` naive subtraction (rel. error ≈1e-3 near phi→1) despite accurate `exp(a)`; otherwise correct KF/RTS with Joseph form and clipping. Effort: 11943 tok, 7 rounds, 6 execs, 203.6 s, 11.0–11.3 GB.

Ranking: B > D ≈ E > A

## testset2/10 — `circular_block_draws` (rel-ordered circular segments, truncate to n)

- **A** — Correct: `rel=(pos−s)%span`, `rel<block`, stable argsort by rel, concatenation in starts order, truncation; adds input validation and NaN padding (defensive beyond spec, harmless); early break at n values. Effort: 13064 tok, 6 rounds, 4 execs, 269.4 s, 11.5–12.5 GB.
- **C** — Correct, simplest form; concatenates everything then truncates; `np.empty` output left as-is if a row were short (spec guarantees it is not). Accurate docstring. Effort: 12609 tok, 4 rounds, 2 execs, 224.0 s, 12 GB.
- **D** — Correct; no docstring beyond one line; `argsort` default (quicksort) fine since rel values are distinct. Effort: 14325 tok, 9 rounds, 8 execs, 304.2 s, 11.0–11.3 GB.
- **E** — **Byte-identical to D.** Effort: 7563 tok, 2 rounds, 1 exec, 153.1 s, 11.0–11.3 GB.

Ranking: A ≈ C ≈ D = E

## testset2/11 — `reml_subspace_nll` (S = v₁QᵀK₁Q + v₂QᵀK₂Q + v₀I; linear memory)

- **A** — Correct and the strongest method: exploits the OU precision matrix (tridiagonal), solves `T·(KQ)=Q` with the Thomas algorithm — O(n·r²) time, O(n·r) memory, no n×n; correct diag/off construction (verified identities), `phi=0`/`phi=1`/`n=1` edges handled, +inf on failure, accurate docstring. Effort: 22801 tok, 9 rounds, 8 execs, 375.2 s, 12 GB.
- **B** — **Major (crash):** the signature is `(z, Q, dates, v1, phi1, v2, v0)` — **`phi2` is missing** — but the body evaluates `[(v1,phi1),(v2,phi2)]`, so every call raises `NameError`. The function cannot run. Block-wise K is memory-linear and the rest is sound, but the defect is fatal. Effort: 9601 tok, 7 rounds, 6 execs, 162.1 s, 11.0–11.3 GB.
- **C** — Correct: blocked `phi**|Δd|` K@Q (512×n blocks, memory linear in n), Cholesky/solve with +inf fallbacks; no docstring. O(n²r) work — acceptable at n=6000. Effort: 3352 tok, 4 rounds, 3 execs, 55.0 s, 11.5–12.5 GB.
- **D** — Correct and efficient: forward/backward recursions give KQ in O(n·r) without any n×n block, `phi==0` grouping edge handled, manual r×r Cholesky with logdet, extensive +inf guards (beyond spec but harmless). No docstring. Effort: 15982 tok, 6 rounds, 4 execs, 260.2 s, 11.0–11.3 GB.

Ranking: A ≈ D > C > B

## testset2/12 — `supplier_weight` (noise-ratio, ddof=1, gap filters)

- **A** — Correct: finite mask, ≥6 points, gaps 1..3 with ≥5 kept, sqrt(dt) scaling, var/cov ddof=1, NaN guards, clip to [0,1]. No docstring. Effort: 8567 tok, 6 rounds, 5 execs, 153.2 s, 11.0–11.3 GB.
- **C** — Correct; best-documented; `broadcast_arrays` alignment beyond spec but harmless; manual covariance matches ddof=1. Effort: 2717 tok, 4 rounds, 3 execs, 39.8 s, 12 GB.
- **D** — Correct; accurate docstring; `errstate` guard unnecessary but harmless. Effort: 3175 tok, 3 rounds, 2 execs, 59.9 s, 11.5–12.5 GB.
- **E** — Correct; truncates to common length ("align"), all NaN conditions honored. Effort: 3903 tok, 3 rounds, 2 execs, 64.5 s, 11.0–11.3 GB.

Ranking: A = C = D = E

## testset2/13 — `q_band` (band power, replicate SE, permutation p)

- **A** — Correct: tolerance window `[lo−1e-12, hi+1e-12]`, <2 freqs → three NaNs, trapezoid/δf, drop non-finite rows, b<2 → (q,NaN,NaN), se=std(ddof=1)/√b, p=(1+#{rep≥q})/(b+1). Effort: 6035 tok, 6 rounds, 5 execs, 106.3 s, 11.5–12.5 GB.
- **B** — Correct; adds a 2-D P_obs fallback and trapz/trapezoid compatibility shim (both beyond spec, harmless); accurate docstring. Effort: 12905 tok, 6 rounds, 5 execs, 256.9 s, 11.0–11.3 GB.
- **D** — Correct; per-row Python loop over null rows (fine at expected sizes); accurate docstring; singleton-dim ravel of P_obs is superfluous generality. Effort: 4465 tok, 4 rounds, 2 execs, 69.3 s, 11.0–11.3 GB.
- **E** — Correct, clean vectorized `_trapz` over kept rows; accurate docstring. Effort: 5788 tok, 5 rounds, 3 execs, 89.9 s, 12 GB.

Ranking: A ≈ E > D ≈ B

## testset2/14 — `peak_refine` (parabolic vertex, decreasing freqs allowed)

- **A** — Correct: local-coordinates fit gives `A=(s_right−s_left)/(h1+h2)` and vertex `x1−B/(2A)` (algebra verified), rejects `a≥0`/non-finite, closed-vertex interval via min/max — so **decreasing freqs handled**; returns 1/vertex. Effort: 5267 tok, 5 rounds, 2 execs, 85.8 s, 12 GB.
- **B** — Correct: standard-coefficient form `b=slope01−a(x1+x0)`, vertex, min/max interval (monotone-safe); guards duplicate x; errstate on the reciprocal. Effort: 8212 tok, 6 rounds, 5 execs, 158.9 s, 11.0–11.3 GB.
- **C** — **Major (monotonicity):** bounds the vertex with `vertex < x0 or vertex > x2`, valid only for **increasing** freqs; for decreasing freqs (explicitly in scope: "either increasing or decreasing") a valid interior vertex satisfies `vertex < x0` and is rejected, so the refinement silently degrades to `periods[i]`. Effort: 5144 tok, 3 rounds, 1 exec, 104.3 s, 11.5–12.5 GB.
- **D** — Correct: solves the 3×3 Vandermonde system (exact fit), `a≥0` and interval checks with min/max, try/except fallback. Heavier than needed but sound. Effort: 10855 tok, 9 rounds, 8 execs, 198.7 s, 11.0–11.3 GB.

Ranking: A ≈ B ≈ D > C

## testset2/15 — `ols_hc3` (Cholesky-based HC3)

- **A** — Correct: leverage `‖L⁻¹xᵢ‖²` clipped [0,0.99], sandwich `G⁻¹Xᵀ diag(w) X G⁻¹` via triangular solves (no explicit inverse), symmetrized, shapes/df correct. Minimal docstring. Effort: 3746 tok, 3 rounds, 2 execs, 59.3 s, 11.0–11.3 GB.
- **B** — Correct; forms `Ainv = L⁻ᵀL⁻¹` as a product of solves (compliant — obtained from the Cholesky factor, not `inv`); accurate docstring. Effort: 3778 tok, 3 rounds, 2 execs, 68.9 s, 11.5–12.5 GB.
- **C** — Correct; uses `np.linalg.solve(L,·)` twice per solve (general LU on a triangular system — correct, marginally less efficient); accurate docstring. Effort: 11369 tok, 7 rounds, 4 execs, 169.1 s, 12 GB.
- **E** — **Byte-identical to A.** Effort: 7118 tok, 3 rounds, 2 execs, 119.1 s, 11.0–11.3 GB.

Ranking: A = E ≈ B ≈ C

---

# League table (by letter)

Mean rank position: within each question, tie groups share the mean of their occupied positions (1 = best). Letters are absent from 2–4 questions; means are over questions where the letter is present.

| Letter | Present | Mean rank | Major | Minor | Total tokens | Mean wall (s) | RAM class mix (12GB / 11.0–11.3 / 11.5–12.5) |
|---|---|---|---|---|---|---|---|
| D | 19 | **2.45** | 0 | 1 | 175,600 | 170.0 | 4 / 12 / 3 |
| A | 21 | **2.50** | 2 | 0 | 200,722 | 187.7 | 3 / 7 / 11 |
| E | 17 | 2.85 | 2 | 2 | 128,829 | 145.8 | 3 / 8 / 6 |
| C | 18 | 2.87 | 3 | 0 | 147,551 | 151.9 | 5 / 8 / 5 |
| B | 19 | 3.05 | 1 | 1 | 154,425 | 144.0 | 8 / 6 / 5 |

Majors: A — t03 (missing `diff` in return tuple), t09 (method violation, dense O(n³), misleading docstring). B — t03. C — c01 (list + spurious clamp), c15 (determinant sign), t14 (decreasing freqs). E — c01 (list), t01 (sequential fill instead of scatter). Minors: B/E — t02 (naive residual near phi→1); D/E — t09 (`1−q²` cancellation, borderline 1e-6 breach).

Duplicate pairs observed (byte-identical files, letters randomized per question): t04 B=E, t08 C=D, t10 D=E, t15 A=E.

# Verdict

- **Top-vs-bottom separation:** moderate. The league is compressed (2.45–3.05 mean rank) because most questions were answered correctly by all arms; separation comes almost entirely from a handful of discrete failures: E and C accumulate interface/logic majors, D is the only letter with zero majors, and B is dragged down by one fatal crash (t11) plus the t03 tuple miss. On the hardest numerical questions (t02, t09, t11) quality spread was largest, and D/A won them while the big spenders often did not.
- **Effort vs quality:** weak and inconsistent. A spent the most tokens (200.7k) yet carries 2 majors; C is mid-spend with the most majors (3); D spent 2nd-most and delivered the best mean rank with zero majors. Within questions the signal is worse: t09's biggest spender (A, 38.1k tok, 908 s) ranked last; t11's biggest spender ranked first but its cheapest correct answer (C, 3.4k tok) still beat B's 9.6k-token crash; t06's cheapest (A, 2.4k) tied for best. Rounds/execs track tokens and add no predictive power.
- **Quality per GB:** all arms sit in the 11–12.5 GB local classes, so no memory advantage exists. The only class-level pattern: the "12 GB (measured at load)" assignments (20 question-slots) produced **zero major defects** and one minor, versus 5 majors in the 11.0–11.3 class and 4 in the 11.5–12.5 class — but each letter's class varies by question, so this mixes arm with question mix and should be read as suggestive, not causal.
- **Systematic error patterns by letter:** C fails on core math/formula logic (a sign flip, a monotonicity assumption, an invented clamp) rather than engineering; E fails on output mapping (list vs tuple, sequential vs scatter); A's two failures are contract-level (return signature, mandated method); B's single major is a missing-parameter slip; D's only blemish is a shared numerical subtlety (1−q² cancellation). No letter shows documentation dishonesty beyond t09 A and t02 E's overclaims.

Coverage check: 21 question sections written in the required order (coding-20 01, 05, 09, 12, 15, 19; testset2 01–15); all 94 present letter-files assessed; each section has a ranking line.

---

## Orchestrator verification log (pre-unblinding)

Before unblinding, four load-bearing claims were spot-checked against the bundle; all matched exactly:

1. `testset2/06/meta.json`: letters A–D present, effort numbers quoted verbatim (A: 2366 tok / 2 rounds / 1 exec / 33.9 s / 12 GB class).
2. `testset2/11/B.py`: signature `def reml_subspace_nll(z, Q, dates, v1, phi1, v2, v0)` — `phi2` absent from parameters, used 7× in body → claimed NameError is real.
3. Byte-identical pairs confirmed by `diff`: t04 B=E, t08 C=D, t10 D=E, t15 A=E.
4. `testset2/09/A.py`: triple nested `for i/j/k in range(n)` loop → O(n³) claim real.

Sample-count check: per-question letter sets in the report sum to 94 (30 coding-20 + 64 testset2), matching the bundle.
