# Test set II · Python · calibration and source map

Environment: Python 3.14.5 (`~/micromamba/envs/datenspende/bin/python`), NumPy
2.4.6, macOS arm64.
Run `python3 check.py` from this directory. It loads `solutions/qNN.py`,
compares each function against an independent reference (brute-force loops,
dense linear algebra, or 60–80-digit `decimal` arithmetic), and then runs
negative tests that are confirmed to fail plausible wrong implementations.

Status: 15/15 checks pass. The five negative tests below fail with the stated
margins, so each marks a real numerical-stability requirement rather than a
cosmetic preference.

## Difficulty key

M = medium, H = hard; the number is a subjective expected solve rate for a
strong model with one attempt, in percent.

| id | function | class | expected | source provenance |
|----|----------|-------|----------|-------------------|
| 01 | `boot_indices` | M | 60 | `REPRO/src/repro/core/bootstrap.py:75` (`draw_indices`) |
| 02 | `ar1_profile` | M | 45 | `REPRO/src/repro/core/primitives.py:263` (`profile_ar1_mle`); `datenspende_infradian_repro/src/infradian_repro/vendor/upstream/02_compute_endpoints_and_nulls.py:194` |
| 03 | `paired_diff` | M | 55 | `REPRO/src/repro/core/matched.py:373` (`_paired_difference_arrays`) |
| 04 | `rcs_d2` | M | 40 | `REPRO/src/repro/core/bootstrap.py:151` (`_d_rcs`); basis in `primitives.py` (`rcs`) |
| 05 | `bt_spectrum` | M | 40 | `REPRO/src/repro/core/spectra.py:299` (`AutocorrMethod.prepare`) |
| 06 | `band_counts` | M | 75 | `REPRO/src/repro/core/matched.py:213` (`_common_support_table`) |
| 07 | `window_starts` | M | 50 | `REPRO/src/repro/core/primitives.py:203` (`find_qualifying_windows`) |
| 08 | `adjust_pvalues` | M | 70 | `REPRO/src/repro/core/models.py:324` (`_adjust_pvalues`) |
| 09 | `rts_smooth` | H | 25 | `REPRO/src/repro/core/ssm.py:12,509`; native Joseph-form kernel |
| 10 | `circular_block_draws` | H | 35 | `REPRO/src/repro/core/nulls.py:127` (`MbbNull._blocks`) |
| 11 | `reml_subspace_nll` | H | 25 | `REPRO/src/repro/core/reml.py:165` (`_objective_and_gradient_core`) |
| 12 | `supplier_weight` | H | 45 | `REPRO/src/repro/core/fusion.py:177` (`_estimate_supplier_weight`) |
| 13 | `q_band` | H | 55 | `REPRO/src/repro/core/endpoints.py:480-484` |
| 14 | `peak_refine` | H | 45 | `REPRO/src/repro/core/endpoints.py:258` (`_refined_peak_period`) |
| 15 | `ols_hc3` | H | 60 | `REPRO/src/repro/core/models.py:58` (`ols_hc3`) |

No file under `/Users/bulat/Documents` was modified.

Relation to `GemmaChat/coding-20`: no function is reused. Question 01 is the
row-stratified index generator behind R #17 but requires exact NumPy PCG64
reproducibility rather than caller-supplied R RNG; 04 differentiates the RCS
basis a second time (R #13 asks for the first derivative and propagates NA
differently); 07 reuses the expanded90 geometry of R #11 but returns all
greedy disjoint starts; 11 and 15 are REML/HC3 routines that do not appear in
the first set.

## Per-question notes

**01 · Stratified index draws.** Exact-match check against a per-cell
`rng.choice` reference plus structural assertions (all drawn positions belong
to the source cell; counts match). Traps: grouping on the concatenated
`label|stratum` string merges cells when a label contains the delimiter;
visiting cells in hash/set order breaks seed reproducibility; singleton cells
must still draw. Returns `int64`; empty input is `(B, 0)`.

**02 · Profile AR(1) criterion.** Reference is 80-digit `decimal` on the exact
double inputs. Traps: `1 - phi**(2*gap)` and `log(1 - phi**2)` lose the leading
digits as `phi -> 1`; squaring raw 1e200 observations overflows. Reference
normalizes by `max|y|`, restores scale in log space, and uses
`-expm1(2*gap*log(phi))`. All-zero series returns `-inf`.

**03 · Paired draw intervals.** Reference is an explicit per-column loop.
Traps: row support is defined per matrix (`any` finite in each), not per row
pair; a column that is all-NaN after row selection must yield NaN bounds
without a `RuntimeWarning` (enforced with warnings-as-errors); `nb == 0` when
no column survives even if rows do. Percentiles are type-7 and ignore NaN
within a column. Pinned cases: a row with finite `A` but all-NaN `B` is
dropped (per-matrix support), and an input with no surviving row returns
`diff`, NaN bounds of `len(diff)`, and `nb = 0`.

**04 · RCS second derivative.** Reference evaluates the defining
max-cube expression. Traps: the analytic value is exactly zero outside
`[k1, k4]`, but computing the bracket at large x cancels catastrophically
(negative test at x=1e12). Clamping finite x to the last knot before
evaluating restores exact zeros. Non-finite inputs must map to NaN, not 0.

**05 · Bartlett spectrum.** Reference is an O(n^2) double loop over pairs.
Traps: autocovariances are means over observed pairs at each exact lag, with
empty lags contributing zero; the window is `1 - k/(L+1)` (not
`1 - k/L`); `L` is capped by the date span. Degenerate lengths are pinned:
n = 0 returns NaN at every frequency, n = 1 has span 0 and L 0 so every
frequency returns `e[0]**2`. Allocation check: a 6000-point
series with `L=20` must stay under 6 MB of traced peak, so an n×n lag matrix
fails.

**06 · Banded sex counts.** Exact integer/bool comparison. Traps: right-open
bands (`searchsorted(..., side="right") - 1`), observation at the last edge
is excluded, sex values other than exactly 0/1 are dropped, and `shared`
needs both columns positive. Column order is female then male.

**07 · Repeat windows.** Reference re-checks all candidates by brute force.
Traps: right-open 30-day blocks; starts must be observed days and may be 0;
the 10-per-block rule does not imply 90 total (60 ≠ 90), so both clauses
matter; greedily accepted windows must be ≥180 days apart.

**08 · Adjusted p-values.** Reference is an explicit rank loop. Traps:
non-finite p stay NaN and are excluded from `m`; finite values are clipped to
[0,1] before ranking (so input 2.0 becomes 1.0); BH needs a right-to-left
cumulative minimum, Holm a left-to-right cumulative maximum, both capped at
1; ties must receive equal values. The inverse permutation is
`p_bh[ok[order]] = bh`.

**09 · RTS smoother.** Reference is exact Gaussian conditioning solved in
60-digit decimal (posterior mean and marginal variance from the dense
covariance). Traps: the transition variance is `var*(1 - q^2)` with
`q = phi**gap`; Joseph-form covariance updates keep the reported variances
nonnegative; variances are clipped at zero. The plain `(1 - K)*P` update is
a real defect: with `K ~ 1` (phi within 1e-13 of 1, noise 1e-12) the
filtered variance inherits the rounding of `1 - K` at magnitude 1 and the
smoothed mean errs by 4.8e-4 relative (negative test). The former `expm1`
mandate was removed after adjudication: every double `q` near 1 equals
`1 - j*2**-53`, so `q*q` rounds back to within half an ulp of
`1 - j*2**-52`, and Sterbenz makes `1 - q*q` exact given the rounded square;
the resulting `1 - q^2` error is at most ~2e-9 relative in the worst band
and measured <= 5e-14 end to end, so no in-domain input separates `expm1`
from the naive form.

**10 · Circular block draws.** Reference is a direct per-start calendar-day
filter. Traps: selection must be by circular offset `(pos - s) mod span`, and
within a segment sorted by that offset — raw date order is wrong when the
block wraps; multiple starts are concatenated in the given order and the row
is truncated to n. A gap-free calendar reduces to contiguous index blocks.

**11 · Subspace REML.** Reference forms the dense n×n kernel and solves with
`numpy.linalg.cholesky`. Traps: `log(det(L))` is the log of the Cholesky
diagonal product (i.e. half the log determinant of S), and the quadratic form
is `||L^{-1} z||^2 = z^T S^{-1} z`; failure of the factorization or a
non-finite input must return `+inf`, not raise. Allocation check at n=6000,
r=4 enforces chunking of the n×r Gram product (a dense n×n array is 288 MB
and fails the 60 MB ceiling).

**12 · Noise-ratio weight.** Reference repeats the definition literally.
Traps: masking is on both series, then consecutive kept dates (not raw
adjacent rows) define gaps; the `dt` scaling by `sqrt(dt)`; sample variance
and covariance use `ddof=1`; a non-finite or ≤1e-10 denominator returns NaN
before the covariance is used; the ratio is clipped to [0,1]. The
near-gap count is checked on kept points (need ≥5), with ≥6 kept points.
The ddof convention is pinned through the 1e-10 floor rather than the ratio
(cov/var is ddof-invariant): a case with `var_1(dp) = 1.1e-10 > 1e-10` but
`var_0(dp) = 8.8e-11 <= 1e-10` returns 1.0 under ddof=1 and NaN under ddof=0.

**13 · Band power contrast.** Reference recomputes the trapezoids. Traps:
the band mask has a ±1e-12 tolerance; fewer than two frequencies returns
three NaNs; replicates with any non-finite value in the band are dropped
row-wise; `se` is the Monte-Carlo standard error `std/sqrt(b)` with `ddof=1`;
the p-value is `(1 + #{rep >= q})/(b+1)` (a replicate equal to `q` counts).

**14 · Parabolic peak period.** Reference solves the 3×3 Vandermonde system.
Traps: the parabola is in frequency, not period, and the answer is
`1/x_vertex`; boundary peaks return the stored period; the maximum's FIRST
index decides, pinned by tie cases (a tie across the first boundary stays
unrefined, a tie at the far end or in the interior still fits through the
first maximiser's triple). The two fallback branches (non-positive leading
coefficient, vertex outside the three-point span) are dead code in exact
arithmetic: with `P[i] > P[i-1]` and `P[i] >= P[i+1]` the fitted leading
coefficient is negative and the vertex lies in
`((x_{i-1}+x_i)/2, (x_i+x_{i+1})/2]`, inside the span; they are kept as
defensive text and are reachable only through rounding-level degeneracy,
which the tests deliberately avoid. Inputs must be preserved.

**15 · HC3 sandwich.** Reference inverts `X'X` densely and applies the same
leverage clip. Traps: HC3 weight `resid^2/(1-h)^2` with `h` clipped to 0.99
(the unclipped covariance differs by 39% in `cov[1,1]` on the negative-test
design); `df = n - p`, not n; Cholesky-based `(X'X)^{-1}` and a symmetric
covariance; shapes must be `(p,), (p,p), (n,)`. Symmetry is checked to
`1e-14*max(1, max|cov|)`: with large noise (`max|cov| ~ 6e4`) the rounding
asymmetry of any correct implementation is ~4e-12, far above a fixed 1e-14
band; that case is pinned.

## Negative tests (verified in `check.py`)

| question | wrong implementation | measured failure | tolerance |
|----------|----------------------|------------------|-----------|
| 02 | `1 - phi**(2*gap)` and `log` of it, phi=0.999999995 | nll absolute error 2.50e-09 | 1e-12 |
| 04 | unclamped RCS second derivative at x=1e12 | column 1 = 9.16e-07, must be exactly 0 | exact 0 |
| 09 | RTS gain `q*P_filt` without dividing by `P_pred` | smoothed-mean relative error 7.70e-02 | 1e-6 |
| 09 | plain `(1 - K)*P` covariance update (phi = 1-1e-13, noise = 1e-12) | smoothed-mean relative error 4.85e-04 | 1e-6 |
| 15 | unclipped leverage in HC3 | `cov[1,1]` relative difference 0.393 | 1e-6 |

The Q2, Q4 and Q15 cases are genuine numerical-stability traps: a correct
high-level algorithm still fails if the cancellation or guard is mishandled.
Both Q9 cases target the smoother recursion rather than floating-point
conditioning. The former `expm1` clause is not used as a negative test
because it is unenforceable (see the Q9 note): the naive `1 - q*q` stays
within 5e-14 relative end to end on every in-domain input tried.

## Revision pass (adversarial review)

An execution-based review re-derived the oracles, stress-tested the reference
solutions against the written contracts, and fixed the defects below. All 15
questions pass after the revisions.

- Q05 (reference solution + spec + cases): the spec said only "handle n < 2",
  which is unactionable, and the reference crashed on `t[-1]` for n = 0. The
  spec now states the two degenerate behaviours exactly (n = 0: NaN at every
  frequency; n = 1: span and L are 0, every frequency returns `e[0]**2`),
  "strictly increasing" replaces "increasing", and both cases are pinned in
  the harness. The reference gained the n = 0 early return.
- Q09 (spec + negative test): the `expm1` mandate was unenforceable, while the
  Joseph-form requirement is enforceable but was untested; see the Q9 note.
  The spec now mandates Joseph form and states the accuracy contract without
  naming a device; a second negative test (plain `(1 - K)*P` update) pins the
  Joseph clause at 4.8e-4 relative error.
- Q12 (harness): `atol=0.0` comparisons fail a legitimate solution that
  returns a tiny positive weight where the reference clips to exactly 0.0
  (the sign of a ~1e-18 covariance is rounding-dependent); relaxed to
  `atol=1e-12`. The ddof=1 convention is now pinned through the 1e-10 floor;
  the ratio itself cannot pin it because cov/var is ddof-invariant.
- Q14 (spec + cases): `argmax(P)` did not state tie behaviour; the spec now
  says "first index attaining the maximum", declares finite entries and
  n >= 1, and tie cases pin the semantics. The two fallback branches are
  documented as dead code in exact arithmetic (see the Q14 note).
- Q15 (harness): the symmetry check used a fixed 1e-14 absolute band, below
  the rounding of any correct implementation once cov entries are large; made
  scale-aware and pinned with a large-noise case.
- Q13 (spec): declared `P_obs` finite and `delta_f > 0` explicitly; the
  unstated precondition left the NaN-replicate clause ambiguous about whether
  `P_obs` itself could be non-finite.
- Q03 (harness): added pinning for per-matrix row support (a row with finite
  `A` but all-NaN `B` is dropped) and for the no-row-survives return shape.
- prompts.jsonl: rebuilt from questions.md. The doubled `Python · Python ·`
  title prefix (an authoring slip; the kernels half uses a single language
  tag) is now the single `Python ·`. The preamble is byte-identical to the
  original, unchanged question bodies are byte-identical, and the only body
  changes are the four retouched questions (05, 09, 13, 14).
