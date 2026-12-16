# minimax-m31-flash-ck — run notes

21 standalone Python numerical questions (coding-20 qids 1, 5, 9, 12, 15, 19; testset2-python qids 1–15).
Confidence scale: 1 = low, 5 = high.

## coding-20

- **01 ages** — integer civil-from-days (Hinnant) for the proleptic Gregorian date, then completed years since
  (birth, Dec 1 / Jan 1 / Dec 31) with the birthday counted; verified against `datetime` for every day in
  [-719162, 2932896]. Confidence 5.
- **05 se** — per-row quadratic form `einsum('ij,jk,ik->i', X, V, X)`, negative variances clipped to 0; no n×n
  allocation (200k×20 in 0.08 s). Confidence 5.
- **09 power** — pairs stacked to (..., k, 2), `einsum('...ki,kij,...kj->...k', pairs, G, pairs)`, divided by the
  broadcast rss and clipped to [0,1]; fully vectorised, no Python loops. Confidence 4 (assumes the pair form is
  [c,s]ᵀ G_i [c,s]).
- **12 spectrum** — whiten by triangular solves (L w = Qᵀy), per-frequency SVD of the transformed 2-column design,
  keep left singular vectors with s > 1e-10·smax, partial R² = energy of the projection / total transformed energy
  (no centring), 0 when the energy is 0; rank-0/1 handled without pseudo-inverses. Confidence 3 (main risk: whether
  "partial R²" should use centred total energy instead of raw energy).
- **15 reml** — Cholesky whitening of y and X, reduced QR of the whitened design, log dets from diag(C) and diag(R),
  includes (n−p)·log(2π)/2 and the fixed-effect term log|XᵀV⁻¹X|, no design-only normalisation; checked against an
  inverse-based formula. Confidence 5.
- **19 bands** — columns with finite points retained, rows kept only when a−b is finite on *every* retained column,
  ddof=1 column SDs, type-7 95th percentile of the row maxima of |diff−point|/SD as one common multiplier.
  Confidence 4 (strict row filtering is the main ambiguity).

## testset2-python

- **01 boot_indices** — cells keyed by the exact (label, stratum) tuple, visited in sorted pair order, one
  `Generator(PCG64(int(seed))).choice(positions, size=(B, cell_size), replace=True)` per cell, block scattered into
  the cell's ascending positions; matches an independent re-implementation of the description. Confidence 5.
- **02 ar1_profile** — log-space evaluation: q = exp(dt·log1p(phi−1)), 1−q² = −expm1(x)(1+q), innovation terms in
  logs combined by log-sum-exp; matches an mpmath (60–80 dps) reference to <1e-12 relative for magnitudes
  1e−200…1e200 and phi within 1e-13 of 1; −inf when all y are zero. Confidence 5.
- **03 paired_diff** — shape validation with ValueError, columns kept when both point values are finite, rows kept
  when they hold a finite A and a finite B, `nanpercentile` (type-7) down the columns ignoring NaN, warnings
  suppressed for all-NaN columns. Confidence 4 (row filter uses the full row, not only the kept columns).
- **04 rcs_d2** — analytic 6·bracket/(d−k₀)² on x clamped to ≤ d, with masking so the zeros for x ≤ k₀ and x ≥ d
  are exact (not cancellation artefacts); NaN/inf → NaN; empty/singleton x supported. Confidence 5.
- **05 bt_spectrum** — lag pair sums computed one lag at a time through a day-index lookup table (no n×n, n=6000 with
  L=20 runs in well under a second), Bartlett weights, chunked cosine matrix; verified against an O(n²) reference.
  Confidence 5.
- **06 band_counts** — searchsorted band index, half-open bands, ages outside the range and non-finite age/sex
  ignored, sex not in {0,1} dropped, int64 counts (female column 0, male column 1) plus the both-positive flag.
  Confidence 5.
- **07 window_starts** — binary-search counts for the 180-day window and the six 30-day blocks, greedy acceptance of
  a qualifying start at least 180 days after the previous one; verified against a brute-force scan. Confidence 5.
- **08 adjust_pvalues** — BH via reverse cumulative min of m·p/r, Holm via cumulative max of (m−r+1)·p, capped at 1,
  ties equal, non-finite entries left NaN; verified against a loop reference. Confidence 5.
- **09 rts_smooth** — Kalman filter with the Joseph-form covariance update, then the RTS backward recursion; the
  smoothed covariance uses the *predicted* variance P_{k+1|k} (verified against the exact dense conditional posterior
  and a 1-D quadrature), matching to 1e-8 relative normally and 1e-6 in the extreme regimes. Confidence 5.
- **10 circular_block_draws** — the circular order is a rotation of the date order, so each segment is two contiguous
  slices located by binary search (start reduced mod span); rows truncated to n. Confidence 4.
- **11 reml_subspace_nll** — QᵀK(phi)Q accumulated by two decaying recursions (O(n r²) time, O(n r) memory, no n×n),
  Cholesky of S, value log det L + ½‖L⁻¹z‖², +inf on factorisation failure or a non-finite result; matches dense
  linear algebra to 1e-10 relative at n=6000. Confidence 5.
- **12 supplier_weight** — finite-point filter, dt∈{1,2,3} gap filter (≥5 gaps), √dt scaling, ddof=1 variance of dp
  and covariance of (de, dp), clipped ratio, NaN guards. Confidence 5.
- **13 q_band** — band selection with the 1e-12 tolerance, trapezoidal band integral / delta_f, null rows with any
  non-finite value inside the band dropped, se = std(rep, ddof=1)/√b, p = (1+#{rep≥q})/(b+1). Confidence 5.
- **14 peak_refine** — first argmax; interior peaks fitted with a frequency-centred Vandermonde solve, vertex inside
  the closed interval of the three frequencies → 1/vertex, otherwise the original period. Confidence 5.
- **15 ols_hc3** — Cholesky of XᵀX, θ from two triangular solves, leverage ‖C⁻¹x‖² clipped to [0,0.99], HC3
  covariance assembled as AAᵀ so it is symmetric by construction; verified against the inverse-based formula.
  Confidence 5.

## Verification performed

Every solution was exercised in the scratch directory against an independent reference (dense/naive re-implementation,
`datetime`, `mpmath` at 60–80 dps, or the dense conditional Gaussian posterior), plus edge cases (empty/singleton
inputs, all-NaN inputs, non-contiguous arrays, extreme magnitudes, pre-epoch dates, rank-deficient designs) and
input-immutability checks. The final answer files were re-extracted from disk and re-run through the same suite.
Testing caught five real defects that were fixed: the RTS covariance recursion (must use P_{k+1|k}), a transposed
Vandermonde in the parabola fit, a reversed Cholesky solve order, wrong wrap-around bounds in the circular block
selection, and squared instead of linear lag products in the Bartlett spectrum.

## Self-report on the blind rules

- I read only the 21 assigned prompt files (`coding-20/01,05,09,12,15,19.txt` and `testset2-python/01..15.txt`) and
  wrote only inside `runs/minimax-m31-flash-ck/` and the scratch directory
  `/private/var/folders/gf/.../opencode/scratch-minimax-m31-flash-ck`.
- I did not read, open, search or inspect anything under `benchmarks/`, `analysis/`, `tests/`, git history, or any
  other arm's files under `runs/`. Disclosure: while creating my own output directories I ran one `ls` of the
  `runs/` directory, which printed other arms' directory names only — no file in it was opened, listed or used, and
  no content from it influenced any answer. The AGENTS.md text in my context was supplied by the harness, not
  fetched by me.
- I did not run `grade_check.py`, `bench.py`, private checkers or any other grading tool, and no PASS/FAIL feedback
  was available or used. No web search was performed for any of these problems.
- All real arithmetic is float64; inputs are never mutated; the stated complexity/memory constraints are respected
  (no n×n arrays in coding-20/05, coding-20/12, coding-20/15, testset2/05 and testset2/11; no Python loops in
  coding-20/09).
- All development and testing used `/Users/bulat/Documents/inkling-code/.micromamba/env/bin/python` (Python 3.12,
  NumPy 2.5.5, mpmath 1.4.1). No packages were installed and no environment was modified.

---

## Run record

Model: `tudai/MiniMaxAI/MiniMax-M3.1-Flash` on the TUD:AI endpoint.
Answer mtimes: 2026-12-16 00:52:49 CET; 94 scratch artifacts present.
Grading via `grade_check.py` → `bench.run_check`:
- coding-20 ids 1,5,9,12,15,19: 6/6 PASS
- testset2/python ids 01–15: 15/15 PASS
- Total: 21/21 PASS
