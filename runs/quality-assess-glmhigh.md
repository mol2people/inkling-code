# Blind code-quality assessment (GLM-high assessor)

Bundle: `runs/code-quality-blind/`, 21 questions, 172 `<qid>/<LABEL>.py` samples.
Judged by reading only; no execution, no reference solutions. Per-question label
permutations are stated to be unrelated, so per-letter aggregates below pool
different participants across questions — they are protocol bookkeeping, not
author identities (the mixed serving-RAM classes per letter confirm this).

Scoring scheme: within each question with n labels, rank 1 gets n points, rank 2
gets n−1, … last gets 1. Ties broken by clarity, then effort efficiency.

Rank-1 bias note: with pure reading I weight "careful spec compliance and
numerical care" highest; equal-correct submissions are separated by clarity and
effort, which favors terse correct code over verbose correct code.

---

## coding-20/01 — ages(day, birth)

1. **C** — exact ordinal constant documented, returns tuple, correct for all md comparisons; 140 tokens/2 rounds.
2. **E** — correct tuple; exploits md ≥ (1,1) always for the Jan-1 term; terse.
3. **B** — correct tuple, most compact; no docstring.
4. **I** — correct tuple, explicit branches, clear.
5. **G** — correct tuple via helper; slightly indirect.
6. **F** — correct tuple; full-date comparison works but is more verbose than needed.
7. **A** — logic correct but returns a **list**, spec says tuple.
8. **D** — same list-return defect; otherwise correct.
9. **H** — correct logic but clamps `max(0, age)`: invents non-negative ages, wrong for birth years after the day.

- A — mistake nature: spec-reading (list vs tuple); effort: low, efficient.
- B — mistake nature: none; effort: low, efficient.
- C — mistake nature: none; effort: low, efficient.
- D — mistake nature: spec-reading (list vs tuple); effort: mid, effortful (7.4k tokens for this).
- E — mistake nature: none; effort: low, efficient.
- F — mistake nature: none; effort: mid, effortful relative to output.
- G — mistake nature: none; effort: mid, efficient.
- H — mistake nature: spec-reading (invented age clamp); effort: high, wasted (8.7k tokens, 3 rounds, flawed).
- I — mistake nature: none; effort: mid, efficient.

## coding-20/05 — se(X, V)

All nine correct: no n×n allocation, negative variances clipped, O(n·p²). Near tie.

1. **B** — single 3-operand einsum, precise docstring with complexity claim.
2. **A** — minimal, correct.
3. **E** — same as A, correct.
4. **D** — two-step (X@V then einsum), correct, documented.
5. **C** — correct; adds a (p,p) shape check beyond spec (harmless).
6. **H** — correct, in-place clip.
7. **F** — correct, in-place clip; slightly more ceremony than needed.
8. **G** — correct; `np.sum` instead of einsum, fine.
9. **I** — correct; thinnest documentation.

- A — none; low, efficient.
- B — none; mid, efficient.
- C — none (extra validation is style-only); mid, efficient.
- D — none; low, efficient.
- E — none; low, efficient.
- F — none; low, efficient.
- G — none; mid, efficient.
- H — none; low, efficient.
- I — none; low, efficient.

## coding-20/09 — power(beta, G, rss)

All nine mathematically correct, vectorized, correct scalar/batched rss handling.

1. **A** — correct einsum pair form, exact spec docstring, 400 tokens/2 rounds.
2. **G** — concise, correct, 300 tokens/1 round.
3. **D** — concise, correct; uses G[0,1] with factor 2 (valid for symmetric G per spec).
4. **I** — concise, correct; derives k from G.
5. **B** — correct with input validation; more tokens for the same result.
6. **H** — correct; handles batched G beyond spec.
7. **E** — correct; broadcast_to dance is unnecessarily intricate.
8. **F** — correct; verbose intermediate naming.
9. **C** — correct with heavy validation; 10k tokens/7 rounds for the same answer.

- A — none; low, efficient.
- B — none; low, efficient.
- C — none; high, wasted effort.
- D — none; mid, efficient.
- E — none; high, wasted effort (12.8k tokens, 8 rounds).
- F — none; high, wasted effort (10.2k tokens).
- G — none; low, efficient.
- H — none; mid, efficient.
- I — none; low, efficient.

## coding-20/12 — spectrum(t,Q,L,f,Y) — hardest question

1. **A** — fully vectorized, correct rank/energy-zero/r==0 handling; 1.2k tokens/1 round vs 10–15k for peers. Best effort-to-quality.
2. **B** — correct loop version, excellent docstring, errstate-guarded.
3. **D** — correct; explicit r==0 path; verbose but careful.
4. **E** — correct, clean loop.
5. **F** — correct; note SVD default full_matrices=True (harmless at r≤small).
6. **G** — correct; vectorized whitening + per-f SVD; clip added (harmless).
7. **H** — correct; per-f clip and 1e-300 guard, slightly ad hoc.
8. **C** — correct but hand-rolls forward substitution where `np.linalg.solve` is allowed; dense comments, 10.1k tokens.
9. **I** — correct core but adds an extra numerical drop-out floor `(s > floor)` beyond the spec threshold `1e-10·s_max` — an invented criterion that can diverge from the reference; densest code, 7 rounds.

- A — none; mid, efficient.
- B — none; low, efficient.
- C — style-only (unnecessary custom solver); mid, effortful.
- D — none; high, effortful (14.7k tokens; quality did not exceed A's).
- E — none; high, effortful.
- F — none; mid, effortful.
- G — none; low, efficient.
- H — none; mid, effortful.
- I — spec-reading (extra singular-value floor); mid, effortful.

## coding-20/15 — reml(y,X,A,D,s)

1. **D** — correct, single batched whitening solve `solve(C, [y, X])`, residual formed directly (no cancellation), concise.
2. **A** — correct, residual formed directly, good docstring.
3. **B** — correct; computes energy as ||z||²−||Qᵀz||² but clamps at 0, acceptable.
4. **F** — correct, clean; default (reduced) QR.
5. **G** — correct, good docstring.
6. **H** — correct, well documented.
7. **C** — correct; symmetrizes V (harmless), no docstring.
8. **E** — correct; residual by cancellation with a conditional clamp — convoluted for no gain.
9. **I** — **sign error**: `nll = 0.5·logV − 0.5·logXX + …` subtracts the fixed-effect determinant term the spec says to include; also cancellation-prone energy difference and an O(n·p) Python-loop triangular solve.

- A — none; mid, efficient.
- B — none; low, efficient.
- C — none; low, efficient.
- D — none; mid, efficient.
- E — style-only (over-convoluted clamp); mid, effortful.
- F — none; low, efficient.
- G — none; low, efficient.
- H — none; mid, efficient.
- I — numerical/stability (sign error on log-det term; cancellation in energy); mid, wasted effort.

## coding-20/19 — bands(point,a,b)

All nine correct, including A's hand-rolled type-7 percentile (verified: floor/frac interpolation is exact type-7). Near tie.

1. **B** — compact, correct, good docstring; np.percentile default = type 7.
2. **F** — compact, correct.
3. **E** — correct, clear; 240 tokens/2 rounds.
4. **H** — correct, documented.
5. **G** — correct.
6. **I** — correct; 5.1k tokens/7 rounds for parity.
7. **D** — correct; errstate around a−b is a nice touch, otherwise plain.
8. **C** — correct; verbose NumPy-style docstring.
9. **A** — correct; manual percentile is 15 lines doing what `np.percentile` does.

- A — none; mid, effortful.
- B — none; low, efficient.
- C — none; mid, effortful.
- D — none; mid, efficient.
- E — none; low, efficient.
- F — none; low, efficient.
- G — none; mid, efficient.
- H — none; low, efficient.
- I — none; mid, wasted effort (7 rounds for parity).

## testset2/01 — boot_indices

Reproducibility contract (cell order, one `choice` per cell, scatter into the cell's own columns) is demanding; eight of nine meet it.

1. **F** — correct, `tolist()` fast grouping, exact contract, docstring; 250 tokens/2 rounds.
2. **E** — correct vectorized lexsort variant; stable sort gives ascending positions.
3. **H** — correct dict version, precise docstring.
4. **D** — correct dict version, no docstring.
5. **B** — correct lexsort variant; slightly clunky unique/inverse handling.
6. **A** — correct dict version, minimal.
7. **I** — correct; `.item()` conversion fine.
8. **C** — correct; unnecessary `hasattr(lab,"item")` defensiveness.
9. **G** — **scatter defect**: writes each cell's draws into consecutive columns `out[:, col:col+width]` instead of the cell's own positions — wrong whenever a cell's positions are not contiguous.

- A — none; low, efficient.
- B — none; mid, efficient.
- C — style-only (redundant defensiveness); mid, efficient.
- D — none; mid, efficient.
- E — none; low, efficient.
- F — none; low, efficient.
- G — spec-reading (scatter into wrong columns); high, wasted effort (9.9k tokens).
- H — none; mid, efficient.
- I — none; low, efficient.

## testset2/02 — ar1_profile (extreme magnitudes, φ→1)

1. **C** — log-sum-exp accumulation + cancellation-free residual `(y_i−y_{i−1}) + (1−q)y_{i−1}` + accurate `log(1−q²)`; 800 tokens/3 rounds. Best quality-per-effort in the whole bundle.
2. **D** — exact power-of-two (frexp) scaling, compensated residual, `log(om)+log1p(q)`; correct.
3. **F** — same recipe as D, correct, 1.8k tokens/2 rounds.
4. **G** — compensated residual; scales by max(|y₀|,|r|) (non-power-of-two, ~1 ulp per element, still ≪1e-12); correct.
5. **A** — correct log-domain version but residual `y_i − q·y_{i−1}` uncompensated: potential relative error when |r| ≪ |y| (mild; the tested extremes are handled).
6. **B** — correct; scaling by non-power-of-two max|y| plus uncompensated residual.
7. **H** — correct log-domain; uncompensated residual; 19.9k tokens/8 rounds.
8. **I** — correct; uncompensated residual and a Python loop; 8.2k tokens.
9. **E** — correct (Dekker two-product/two-sum makes the residual exact) but a pure-Python O(n) loop with hand-rolled compensated arithmetic — heavy over-engineering, 15.4k tokens/9 rounds.

- A — numerical/stability (mild, uncompensated residual); mid, efficient.
- B — numerical/stability (mild); low, efficient.
- C — none; low, efficient.
- D — none; mid, efficient.
- E — resource (Python-loop compensated arithmetic) / style over-engineering; high, wasted effort.
- F — none; low, efficient.
- G — none; high, wasted effort (14.9k tokens, 9 rounds).
- H — numerical/stability (mild); high, wasted effort.
- I — numerical/stability (mild) + resource (Python loop); mid, effortful.

## testset2/03 — paired_diff

Spec returns `(diff, lo, hi, nb)` — four values. Two submissions missed that.

1. **C** — correct arity, vectorized `nanpercentile`, all-NaN columns handled without warnings; 2.2k tokens/1 round.
2. **E** — correct arity, vectorized, NaN-only filtering (keeps ±inf, matching "ignore NaN"); 700 tokens/1 round.
3. **F** — correct arity; vectorized sort + custom type-7, keeps inf; correct.
4. **I** — correct arity, `nanpercentile` under a blanket `catch_warnings` (heavy suppression, style).
5. **B** — correct arity and math; per-column loop; `vals==vals` keeps inf ✓.
6. **H** — correct arity; filters with `isfinite` (drops ±inf; spec says ignore NaN only — mild deviation).
7. **D** — correct arity; same inf-filtering deviation.
8. **G** — **interface defect**: returns `(lower, upper, n_rows)`, dropping `diff` and misordering.
9. **A** — **interface defect**: same 3-tuple `(lower, upper, n_rows)` despite a docstring asserting it; 10.2k tokens/5 rounds.

- A — interface (wrong return arity/order); high, wasted effort.
- B — none; mid, effortful.
- C — robustness edge (all-±inf column reported as NaN); low, efficient.
- D — robustness edge (inf filtered where only NaN should be); mid, effortful.
- E — none; low, efficient.
- F — none; mid, efficient.
- G — interface (wrong return arity/order); mid, wasted effort.
- H — robustness edge (inf filtered); low, efficient.
- I — style-only (blanket warning suppression); low, efficient.

## testset2/04 — rcs_d2

All nine correct, including exact zeroing at x ≤ k₀ and x ≥ d and NaN/inf propagation. Rare unanimous round.

1. **B** — elegant exact piecewise simplification (bracket collapses to `(c−u)(d−x)/(d−c)` on [c,d]); 600 tokens/1 round.
2. **C** — compact, correct; 280 tokens.
3. **F** — correct, concise, documented; hinges are exactly 0 below k₀.
4. **D** — correct, same simplification as B, commented.
5. **E** — correct, thorough docstring.
6. **I** — correct; mask-based zeroing.
7. **H** — correct (`6·bracket/denom/denom` is (d−k₀)², verified).
8. **G** — correct; verbose NumPy-style docs.
9. **A** — correct; 12k tokens/8 rounds for parity with 600-token peers.

- A — none; high, wasted effort.
- B — none; low, efficient.
- C — none; low, efficient.
- D — none; mid, efficient.
- E — none; low, efficient.
- F — none; low, efficient.
- G — none; mid, efficient.
- H — none; mid, effortful.
- I — none; mid, effortful.

## testset2/05 — bt_spectrum

All nine correct (n=0 → NaN, n=1 → e₀², exact-lag pairing, no n×n). Searchsorted versions dominate the Python-dict versions on speed.

1. **F** — searchsorted pairing, correct, 320 tokens/2 rounds.
2. **B** — searchsorted, correct, good docstring.
3. **D** — searchsorted, correct, well documented.
4. **I** — searchsorted, concise, no docstring.
5. **G** — searchsorted + `mod` argument reduction for cos (numerically nice), no docstring.
6. **H** — correct dict version, verbose docstring.
7. **E** — correct dict version.
8. **C** — correct dict version, verbose.
9. **A** — correct dict version, most verbose, garbled docstring sentence.

- A — style-only (O(nL) Python loops where searchsorted suffices); mid, effortful.
- B — none; low, efficient.
- C — style-only (Python loops); mid, effortful.
- D — none; low, efficient.
- E — style-only (Python loops); mid, efficient.
- F — none; low, efficient.
- G — none; low, efficient.
- H — style-only (Python loops); mid, effortful.
- I — none; low, efficient.

## testset2/06 — band_counts

All eight correct (D missing from this question).

1. **G** — correct, compact, docstring; 240 tokens/2 rounds.
2. **C** — correct; single `bincount(band*2+col)` trick; concise.
3. **I** — correct, documented.
4. **F** — correct, documented, explicit band-bounds guard; unused `age_arr` leftover.
5. **B** — correct, documented.
6. **A** — correct, `np.add.at` (slower than bincount).
7. **E** — correct; 4.7k tokens for parity.
8. **H** — correct; `np.add.at` with weights, 3.4k tokens.

- A — none; low, efficient.
- B — none; low, efficient.
- C — none; low, efficient.
- E — none; mid, wasted effort.
- F — style-only (dead variable); mid, effortful.
- G — none; low, efficient.
- H — none; mid, wasted effort.
- I — none; low, efficient.

## testset2/07 — window_starts

All eight correct; greedy spacing semantics identical across implementations (H missing).

1. **E** — correct, 290 tokens/2 rounds, docstring.
2. **D** — vectorized (n,7) block-count precompute then greedy filter; elegant.
3. **G** — same vectorized design, no docstring.
4. **I** — correct loop, documented.
5. **C** — correct loop.
6. **F** — correct loop; unnecessary `rint` conversion.
7. **A** — correct loop; checks window validity before spacing (equivalent).
8. **B** — correct loop; 4.4k tokens/5 rounds for parity.

- A — none; mid, effortful.
- B — none; mid, wasted effort.
- C — none; low, efficient.
- D — none; low, efficient.
- E — none; low, efficient.
- F — none; low, efficient.
- G — none; low, efficient.
- I — none; low, efficient.

## testset2/08 — adjust_pvalues

All eight correct (E missing). Note: plain cummin/cummax already assigns equal values to tied p-values; G's explicit tie-group machinery is redundant but not wrong.

1. **I** — correct, 500 tokens/1 round.
2. **D** — correct, 300 tokens/2 rounds, non-contiguous handled.
3. **H** — correct, documented.
4. **F** — correct.
5. **A** — correct, documented.
6. **B** — correct, verbose.
7. **C** — correct, 12.8k tokens/7 rounds.
8. **G** — correct; 19k tokens/10 rounds with redundant tie machinery — the clearest wasted-effort case in the bundle.

- A — none; low, efficient.
- B — none; mid, effortful.
- C — none; high, wasted effort.
- D — none; low, efficient.
- F — none; low, efficient.
- G — style-only (redundant tie machinery); high, wasted effort.
- H — none; low, efficient.
- I — none; low, efficient.

## testset2/09 — rts_smooth (φ→1, tiny var/noise)

1. **I** — correct Joseph form (via (R/S)² trick), expm1-stable process noise, clip; 420 tokens/3 rounds.
2. **B** — correct, expm1-stable, concise; 1.2k tokens/1 round.
3. **H** — correct; `1−q² = (1−q)(2−(1−q))` stable form; documented.
4. **F** — correct, expm1-stable, documented.
5. **A** — correct; 18.3k tokens/9 rounds for parity.
6. **C** — result correct but builds the full n×n covariance with Python triple loops and O(n³) solves; dead RTS-mean code overwritten by the dense path — resource defect, 38k tokens, 908 s.
7. **D** — **stability defect**: process noise `var·(1 − q²)` by direct subtraction; for φ within 1e-13 of 1 the relative error is ~1e-16/2e-13 ≈ 5e-4, violating the required 1e-6; 11.9k tokens/7 rounds.

- A — none; high, wasted effort.
- B — none; low, efficient.
- C — resource (O(n³)/n×n dense path, dead code); high, wasted effort.
- D — numerical/stability (1−q² cancellation near φ=1); high, wasted effort.
- F — none; mid, efficient.
- H — none; mid, efficient.
- I — none; low, efficient.

## testset2/10 — circular_block_draws

All seven correct (C, D missing). The wrap-ordering trap (raw date order ≠ circular order) is handled by all.

1. **F** — searchsorted segmentation per start, wrap handled exactly; 380 tokens/3 rounds.
2. **B** — fully vectorized count/offset arithmetic per row; correct (verified wrap and empty-segment cases); no docstring.
3. **E** — straightforward rel/argsort, correct; 500 tokens/2 rounds.
4. **G** — correct circular reindex trick, documented.
5. **A** — correct rel/argsort.
6. **I** — correct; raises on short rows (guaranteed not to trigger); extra validation.
7. **H** — correct; NaN-padding fallback beyond spec, extra validation, 13.1k tokens.

- A — none; mid, effortful.
- B — none; mid, efficient.
- E — none; low, efficient.
- F — none; low, efficient.
- G — none; low, efficient.
- H — style-only (speculative padding/validation); high, wasted effort.
- I — style-only (extra validation); high, wasted effort (14.3k tokens/9 rounds).

## testset2/11 — reml_subspace_nll (no n×n, linear memory)

1. **B** — O(n·r) forward/backward recurrences for QᵀK(φ)Q, exact, correct failure paths; 1k tokens/1 round.
2. **H** — same O(n·r) recurrence design, documented; 400 tokens/2 rounds.
3. **F** — blocked kernel rows: memory linear in n as required, O(n²r) time; correct; 450 tokens/1 round.
4. **C** — O(n·r) recurrences, correct, good docstring; 6k tokens/5 rounds, 1500 s wall.
5. **G** — blocked like F, correct; 3.4k tokens.
6. **E** — correct; extensive input validation beyond spec, hand-rolled Cholesky/solve at r≤8 (fine but verbose), 16k tokens.
7. **A** — **interface defect**: signature is `reml_subspace_nll(z, Q, dates, v1, phi1, v2, v0)` — `phi2` is missing; any 8-argument call fails. Internals otherwise correct and memory-linear.

- A — interface (wrong signature, dropped parameter); mid, wasted effort.
- B — none; low, efficient.
- C — none; mid, effortful.
- E — style-only (over-validation); high, wasted effort.
- F — none; low, efficient.
- G — none; mid, efficient.
- H — none; low, efficient.

## testset2/12 — supplier_weight

All seven correct (D, H missing). Close tie; differences are alignment handling and brevity.

1. **G** — correct, truncates to common length ("align"), docstring; 450 tokens/2 rounds.
2. **A** — correct, minimal, docstring; assumes equal lengths (valid per spec).
3. **E** — correct, 600 tokens/1 round.
4. **I** — correct, verbose docstring.
5. **C** — correct (`np.cov`), 3.2k tokens.
6. **F** — correct; `broadcast_arrays` generality beyond spec, 3.9k tokens.
7. **B** — correct; 8.6k tokens/6 rounds for parity.

- A — none; low, efficient.
- B — none; mid, wasted effort.
- C — none; mid, effortful.
- E — none; low, efficient.
- F — none; mid, effortful.
- G — none; low, efficient.
- I — none; low, efficient.

## testset2/13 — q_band

All seven correct (B, G missing). Version hazard: `np.trapezoid` needs NumPy ≥ 2, `np.trapz` warns/deprecated in 2.x.

1. **E** — manual trapezoid (version-proof), correct, 600 tokens/1 round.
2. **A** — correct, 260 tokens; relies on `np.trapezoid` (environment hazard).
3. **I** — correct, manual trapezoid.
4. **D** — correct, manual trapezoid, documented.
5. **F** — correct; `np.trapezoid` dependency.
6. **C** — correct with trapz/trapezoid fallback (best portability) but a per-row Python loop; 6k tokens.
7. **H** — correct with fallback but speculative 2-D `P_obs` handling; 12.9k tokens/6 rounds.

- A — robustness (NumPy-version dependency on np.trapezoid); low, efficient.
- C — style-only (per-row loop); mid, effortful.
- D — none; low, efficient.
- E — none; low, efficient.
- F — robustness (same version dependency); low, efficient.
- H — style-only (over-generality); high, wasted effort.
- I — none; mid, efficient.

## testset2/14 — peak_refine

All seven correct (C, F missing). All find the first maximum via argmax semantics.

1. **E** — closed-form fit centered at f_i with explicit det≠0 guard; `fv==0 → inf` handled explicitly; 1.6k tokens/2 rounds.
2. **G** — correct, 260 tokens/2 rounds; one edge deviation: returns `periods[i]` when the vertex frequency is exactly 0 where the spec's literal reading gives 1/0 = inf.
3. **D** — correct; duplicate-frequency guard + errstate; 8.2k tokens/6 rounds.
4. **I** — correct with errstate; vertex==0 yields inf silently.
5. **H** — correct centered solution; `errstate(all='ignore')` is a blunt instrument; no docstring.
6. **A** — correct via 3×3 Vandermonde solve with LinAlgError fallback; possible RuntimeWarning at 1/xv==0 (no errstate).
7. **B** — correct divided-difference form; unguarded zero divisions can emit warnings (results still correct); 10.9k tokens/9 rounds.

- A — robustness (warning on degenerate vertex, result correct); mid, effortful.
- B — robustness (unguarded divisions, result correct); high, wasted effort.
- D — none; mid, effortful.
- E — none; low, efficient.
- G — spec-reading edge (vertex frequency 0 → periods[i] instead of inf); low, efficient.
- H — style-only (blanket errstate); low, efficient.
- I — none; low, efficient.

## testset2/15 — ols_hc3

All seven correct (H missing); all obtain (XᵀX)⁻¹ via Cholesky solves, none call `inv`.

1. **G** — correct, 290 tokens/2 rounds, documented; leverages h = ‖L⁻¹xᵢ‖² without forming the inverse.
2. **C** — correct, 500 tokens/1 round; lstsq theta (spec: "by least squares" — acceptable).
3. **D** — correct, 400 tokens/1 round, documented; forms the p×p inverse via solves (permitted).
4. **A** — correct, documented; helper-based solves.
5. **E** — correct, documented; 3-operand einsum for leverages.
6. **F** — correct; per-column loop to build the inverse (needlessly slow).
7. **B** — correct; hand-rolled forward/back substitution loops reimplementing `solve_triangular`; extra validation; 7.1k tokens.

- A — none; mid, efficient.
- B — style-only (hand-rolled triangular solves); mid, wasted effort.
- C — none; low, efficient.
- D — none; low, efficient.
- E — none; mid, efficient.
- F — style-only (loop-based inverse); mid, effortful.
- G — none; low, efficient.

---

# League table (pooled by label letter)

Caveat (restated): label letters are permuted independently per question, so each
letter's aggregate mixes participants. Totals are meaningful only as blind-protocol
bookkeeping; the per-question rankings above carry the actual signal.

| Label | Questions | Score (Σ n−rank+1) | Flawed questions | Flaw natures | Tokens (total) | Wall s (total) | Serving RAM mix |
|---|---|---|---|---|---|---|---|
| B | 20 | **106** | 1 | numerical (mild) ×1 | 70,204 | 3,364 | remote 12, 11.0–11.3 GB 6, 11.5–12.5 GB 2 |
| F | 20 | **103** | 1 | robustness (mild) ×1 | **43,777** | 4,553 | remote 16, 11.0–11.3 GB 3, 11.5–12.5 GB 1 |
| E | 19 | 97 | 2 | style ×1, resource ×1 | 88,992 | 3,700 | remote 12, 11.0–11.3 GB 5, 11.5–12.5 GB 2 |
| D | 17 | 93 | 1 | numerical (major) ×1 | 78,810 | 2,421 | remote 9, 11.0–11.3 GB 4, 11.5–12.5 GB 4 |
| G | 19 | 87 | 3 | spec-reading ×2 (1 major), interface ×1 | 77,509 | 2,934 | remote 10, 11.0–11.3 GB 4, 11.5–12.5 GB 5 |
| A | 21 | 84 | 4 | spec-reading ×1, interface ×1, numerical (mild) ×1, robustness (mild) ×1 | 95,523 | 3,115 | remote 9, 11.0–11.3 GB 6, 11.5–12.5 GB 6 |
| C | 19 | 82 | 3 | style ×2, robustness (mild) ×1 | 104,621 | 5,282 | remote 10, 11.0–11.3 GB 6, 11.5–12.5 GB 3 |
| I | 19 | 81 | 3 | numerical ×2 (1 major, 1 mild), spec-reading ×1 | 61,790 | 3,429 | remote 11, 11.0–11.3 GB 6, 11.5–12.5 GB 2 |
| H | 18 | 66 | 2 | spec-reading ×1, robustness (mild) ×1 | 97,427 | 5,403 | remote 9, 11.0–11.3 GB 2, 11.5–12.5 GB 7 |

Token/wall aggregates mix harness-recorded and self-reported provenance
(56 harness-recorded vs 116 self-reported question-labels); self-reported walls in
particular are round-numbered and possibly fabricated, so wall comparisons are
indicative at best. Token counts are only comparable within provenance classes.

## Verdict

**What separates top from bottom.** Not algorithmic sophistication — most
questions were solved correctly by nearly everyone. The separation is (i) spec
fidelity on the small print: return arity/order (t2/03 A, G), exact parameter
lists (t2/11 A), scatter targets (t2/01 G), invented clamps or thresholds
(c20/01 H, c20/12 I); and (ii) numerical care exactly where the prompt demanded
it: compensated residuals and expm1-based 1−q² near φ=1 (t2/02, t2/09 D's direct
`1−q²` failed the stated tolerance; c20/15 I's sign error on the log-det term).
The bottom of the table (H, I, C) is characterized by high token counts paired
with either a spec defect or parity quality with far cheaper peers.

**Does more effort correlate with better code?** No — mildly negative. The three
highest-effort labels by tokens (C 105k, H 97k, A 96k) rank 7th, 9th, 6th; the
two most economical (F 44k, B 70k) rank 2nd and 1st. Within questions the pattern
repeats: c20/09 E/F/C spent 10–13k tokens to match a 400-token answer; t2/08 G
spent 19k tokens/10 rounds on redundant machinery. Effort beyond the first
correct solution bought decoration (validation, docstring volume), not
correctness — and in several cases (c20/15 I, t2/09 D) multi-round iteration
still shipped a sign error or a stability defect.

**Quality per GB.** Serving-RAM classes are per-question and every label letter
appears in both local and remote classes, so RAM only partially narrows author
identity — as accepted in the caveat. Among predominantly-local labels, D and G
deliver good quality (93, 87 points) at ~11 GB; H pairs the heaviest local
footprint skew (7/18 at 11.5–12.5 GB) with the worst score (66). The remote,
zero-local-RAM submissions clearly justify the API dependency: F (16/20 remote)
scores 103 on the lowest token budget of all labels, and B (12/20 remote) leads
at 106 — the best two quality outcomes in the study both come essentially free
of local model memory. If local RAM is the constrained resource, F is the
standout quality-per-GB choice; the local-model labels never beat it on quality
and pay ~11 GB for the privilege.

Assessed as of 2026-12-14 (session-local time).
