# NOTES — qwen38-27b-ck blind screen

All 21 questions solved and submitted as `NN-answer.md`. No grading feedback
was available; no `private/`, `analysis/`, or other arms' `runs/` files were
read at any point (compliant with the mid-task rule). All verification was
against independent references (dense / brute-force / literal-spec
implementations, and analytic cases where relevant) run with the project
interpreter (`/Users/bulat/Documents/inkling-code/.micromamba/env/bin/python`).

## coding-20

- **id 01 `ages`** — age per birthdate using datetime: age = y−birth if
  (y,m,d) ≥ (bm,bd) else y−birth−1, valid years 1–9999. Confidence: high.
  Hard: nothing; Feb 29 and end-of-year boundaries checked.
- **id 05 `se`** — se_i = sqrt(x_iᵀ V x_i) with negative variances clipped to
  0 before the sqrt; computed via t = X@V then (X*t).sum(axis=1) (no n×n).
  Confidence: high. Hard: nothing; checked against a per-row einsum reference
  including an indefinite V.
- **id 09 `power`** — pair beta into (cos, sin) blocks B (...,k,2);
  q_k = B_ki G_kij B_kj via two einsums (batched G (...,k,2,2) supported);
  out = clip(q/rss, 0, 1). Confidence: high. Hard: an early einsum subscript
  bug (summed a free index) — caught against a per-row reference and fixed.
- **id 12 `spectrum`** — transform signals Z = solve(L, (Y@Q).T).T; per-frequency
  SVD of the [c, s] design; project onto left singular vectors with
  sv > 1e-10·max; R² = ||U_rankᵀ z||²/||z||² (0 where energy is 0).
  Confidence: high. Hard: rank threshold for near-degenerate designs.
- **id 15 `reml`** — REML profile likelihood: Cholesky-whiten, reduced QR on
  the transformed design, NLL = 0.5(n−p)log2π + 0.5 log|V| +
  0.5 log|XᵀV⁻¹X| + 0.5 RSS. Confidence: high. Hard: keeping the
  log|XᵀV⁻¹X| term numerically stable via the whitened reduced QR.
- **id 19 `bands`** — kept columns = finite point entries; kept rows =
  finite (a−b) on every kept column; column SD (ddof=1) of surviving
  differences; per-row statistic = max over kept columns of |d−point|/SD;
  multiplier = 95th percentile (numpy linear / type-7); bands = point ±
  mult·SD, NaN elsewhere; <2 rows or 0 columns → two all-NaN vectors.
  Confidence: high. Hard: nothing; verified against an independent loop
  reference plus NaN-column / NaN-row / degenerate cases.

## testset2/python

- **01 `boot_indices`** — group positions by exact (label, stratum) tuple
  (fields kept separate, so a delimiter in a label cannot merge cells);
  Generator(PCG64(int(seed))); cells visited in ascending tuple order,
  one gen.choice(pos, (B, cell_size), replace=True) per cell, scattered back
  column-wise; int64 (B, n). Confidence: high. Hard: the 'a|b' vs 'a'
  delimiter trap — avoided by never joining fields into a string key.
- **02 `ar1_profile`** — q_i = φ^gap, S = y0² + Σ r_i²/(1−q_i²), answer =
  n log(S/n) + Σ log(1−q_i²); log S via a hand-rolled logsumexp so
  magnitudes 1e-200..1e200 don't overflow; φ≈1 handled with
  log1p/expm1 (1−q² = −expm1(2x)); φ = 0 special-cased to avoid log(0).
  Confidence: high. Hard: extreme-magnitude stability — verified vs mpmath
  80-digit reference.
- **03 `paired_diff`** — strict shape validation (ValueError); kept columns =
  both point values finite; kept rows = ≥1 finite value in A and ≥1 in B
  (full row); all-NaN columns pre-substituted with 0 for nanpercentile and
  set back to NaN (no RuntimeWarning); type-7 2.5/97.5 percentiles per column;
  no surviving row/column → (diff, NaN, NaN, 0). Confidence: high. Hard:
  warning-free all-NaN columns under warnings-as-errors.
- **04 `rcs_d2`** — analytic 2nd derivative is exactly piecewise-linear;
  clamp x to d AND explicitly zero x ≥ d / x ≤ knots[0] (clamping alone
  leaves ~1e-16 residuals in ~10% of knot sets). Confidence: high. Hard: the
  clamp-boundary residual.
- **05 `bt_spectrum`** — Bartlett–Tukey: g0 = mean(e²); lag-k products found
  per i by searchsorted(dates, dates[i]+k) + equality check (dates strictly
  increasing integers ⇒ at most one match); spectrum = g0 + 2 Σ_k (1−k/(L+1))
  g_k cos(2πfk), vectorized (K, L) cosine matrix. n=0 → NaNs; n=1 → e0²
  everywhere. Confidence: high. Hard: nothing; ~1 ms at n=6000, L=20.
- **06 `band_counts`** — valid = finite age & finite sex &
  edges[0] ≤ age < edges[-1] & sex ∈ {0,1}; band index =
  searchsorted(edges, age, 'right') − 1 (half-open); sex==1 → column 0
  (female), sex==0 → column 1 (male); int64 (p, 2) counts plus a boolean
  "both columns > 0" vector. Confidence: high. Hard: nothing; 30 random
  cases vs an explicit per-observation reference including exact edge
  values.
- **07 `window_starts`** — scan observed days in order; accept start s if
  ≥180 days after the previous accepted start and [s, s+180) holds ≥90
  observed days with each 30-day sub-block holding ≥10; range counts via
  searchsorted on sorted distinct days (O(n log n)). Confidence: high.
  Hard: the dense 0..299 case (s=180 fails its last block → only start 0).
- **08 `adjust_pvalues`** — finite mask; clip to [0,1]; stable argsort of
  finite values; BH rank r = running minimum over r' ≥ r of m·p_(r')/r'
  (accumulate on the reversed array), Holm = running maximum over r' ≤ r of
  (m−r'+1)·p_(r'), each capped at 1; scatter back through the inverse
  permutation. Confidence: high. Hard: ties — provably contiguous in the
  sort and equal under the running min/max (verified explicitly).
- **09 `rts_smooth`** — Joseph-form Kalman filter + RTS smoother;
  q = exp(gap·log1p(φ−1)), 1−q² = −expm1(2·gap·log1p(φ−1)) so φ within
  1e-13 of 1 stays cancellation-free; variances clipped at 0. Confidence:
  high. Hard: the extreme regime (noise ≫ var, φ≈1) — my naive dense "exact"
  reference was itself unstable (cond(Sig) ~ 1e14); an accurate
  tridiagonal-precision reference and an independent double-precision
  Kalman/RTS both agree with my smoother (worst 1.4e-10 over 300 trials), so
  ~1e-4 corner deviations are inherent double-precision limits, not a bug.
- **10 `circular_block_draws`** — span = dates[-1]−dates[0]+1,
  pos = dates−dates[0]; per start st, rotate the date-sorted index order to
  begin at the first date ≥ st (searchsorted), mask circular offsets
  rel = (pos−st) mod span < block, concatenate per row, truncate to n.
  Confidence: high. Hard: circular ordering when a block wraps past the last
  date (earlier "mismatches" were my own test generating non-increasing
  dates).
- **11 `reml_subspace_nll`** — S = v1·QᵀK(φ1)Q + v2·QᵀK(φ2)Q + v0·I,
  K[i,j] = φ^|dd[i]−dd[j]|; each QᵀKQ via stable first-order recurrences
  (C[i] = Q[i] + φ^gap·C[i−1], D[i] = φ^gap·(Q[i+1]+D[i+1]),
  QᵀKQ = QᵀC + QᵀD) — O(nr), no n×n, no overflow; lower Cholesky,
  log det = Σ log diag, quadratic via triangular solve; +inf on
  factorization failure / non-finite result. Confidence: high. Hard: a first,
  algebraically-wrong separable decomposition overflowed; the recurrence form
  fixed it (worst relerr vs dense 3.1e-16 at n=6000).
- **12 `supplier_weight`** — keep finite s/e indices (≥6), gaps dt ∈ 1..3
  between consecutive kept points (≥5), scale = √dt, ds/de/dp per gap,
  denom = var(dp, ddof=1) (NaN if ≤ 1e-10 or non-finite), num = cov(de, dp,
  ddof=1), clip ratio to [0,1]. Confidence: high. Hard: diff must be over
  the kept subsequence, not the full array (early bug, fixed).
- **13 `q_band`** — band mask with ±1e-12 tolerance; manual trapezoid (no
  np.trapz); drop null rows with any non-finite entry in the band;
  se = std(rep, ddof=1)/√b; p = (1 + #{rep ≥ q})/(b+1); (q, nan, nan) paths
  for <2 selected frequencies and b < 2. Confidence: high. Hard: nothing;
  300 trials vs a literal list-based spec reference.
- **14 `peak_refine`** — i = first argmax; edge indices → periods[i];
  parabola through the three neighbors in closed form centered at the peak
  frequency (shift-invariant quadratic coefficient, no Vandermonde
  conditioning); fallback to periods[i] if leading coefficient
  non-finite/≥0 or vertex outside the closed frequency span; else 1/vertex
  (inf if vertex = 0, no warning). Confidence: high. Hard: nothing — the
  centered form outperforms np.polyfit on huge frequencies (worst vs polyfit
  reference 1.2e-12 on normal grids).
- **15 `ols_hc3`** — Cholesky of XᵀX; (XᵀX)⁻¹ and θ via two triangular
  solves (no explicit inverse); h = einsum diagonal of XA Xᵀ clipped to
  [0, 0.99]; w = resid²/(1−h)²; cov = XAᵀ(D XA) symmetrized; df = n−p as
  int. Confidence: high. Hard: nothing (worst vs lstsq/inv reference ~3e-12;
  clip verified to trigger at h = 1.0).
