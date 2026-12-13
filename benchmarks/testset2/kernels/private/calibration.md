# Test set II · calibration and provenance

Fifteen C11 kernels adapted from the REPRO numerical stack. The questions are new
exercises; no participant records or model transcripts were copied. All source
references below are read-only provenance for the computation, not files the solver
needs.

## How this set was checked

`check.py` emits one C translation unit per question containing a `main()` and
test vectors written as exact hexadecimal floating-point literals. It compiles the
candidate with `cc -std=c11 -O2 -fno-fast-math`, links only `-lm`, runs every case,
and compares each output against an oracle with

```
|got - exact| <= max(atol, rtol * |exact|)
```

or an exact NaN/Inf match. Oracles are Python `math.fsum` evaluations of the stated
sums, `numpy.linalg.eigvalsh` for the 3x3 eigenvalues, and an 80-digit `mpmath`
evaluation for the Kalman inverse. Tolerances in the harness mirror those printed in
`questions.md`; the harness uses the `max(atol, rtol*|exact|)` union, so an absolute
floor also covers answers near zero. Each question also compiles a deliberately naive
variant; the run fails unless at least one case of that variant misses tolerance.

Run:

```
~/micromamba/envs/datenspende/bin/python check.py
```

Latest result: **138 cases, 15/15 questions pass, all 15 naive variants fail at least
one case.** The `worst_relerr` below excludes expected values with `|exact| <= 1e-9`,
where the absolute tolerance governs.

| ID | Tier | Cases | Worst rel. err | Naive variant evidence |
|---|---|---:|---:|---|
| 01 | medium | 7 | 2.66e-11 | drops the cross-covariance and AR terms: 2.682 vs 2.154 |
| 02 | medium | 12 | 1.80e-15 | no degenerate-Gram guard: NaN vs 0 on a constant series |
| 03 | medium | 12 | 0 | nearest-rank instead of type-7: 3.0 vs 2.5 at p=0.5 |
| 04 | medium | 8 | 3.12e-15 | raw sum of squares at offset 1e9: -204.8 vs 1.31e-5 |
| 05 | medium | 8 | 1.32e-14 | `int n*n` overflow and uninitialised output: 8 misses, NaN vs 1.0 |
| 06 | medium | 6 | 0 | divides pair sums by n, not pair count: 0.5 vs 1.5 |
| 07 | medium | 7 | 0 | trapezoid of the signed difference, no endpoint positive part: 0.075 vs 0.27625 |
| 08 | medium | 6 | 1.54e-15 | one-pass `E[T^2]-E[T]^2` at T~1e9: spread 21.15 vs 0.939 |
| 09 | hard | 15 | 5.55e-16 | absolute `p1 <= 1e-30` test: 1e-20 vs -1e-20 at scale 1e-20; also merges a 1e-10 cluster |
| 10 | hard | 9 | 7.81e-10 | pair sums divided by n and no clamp: 0.1047 vs 0 on a constant series |
| 11 | hard | 7 | 1.11e-12 | squares amplitudes at 1e154: inf vs 1.414e154 |
| 12 | hard | 11 | 1.88e-16 | `P/(1-K)` and `(m-K*y)/(1-K)` near K=1: returns 3.0 where the exact value is 3.000000205 |
| 13 | hard | 11 | 2.68e-13 | raw sums on a 1e9 offset: 0.0 vs -1.697e-8; 10338 total misses |
| 14 | hard | 11 | 5.24e-16 | no zero-variance fallback: NaN vs 0.5 on identical lanes; also 0.8415 vs 0.8482 when `sqrt(dt)` is omitted on gaps 1..3 |
| 15 | hard | 8 | 3.79e-14 | drops the `a` factor in the smoother gain: 28630.8 vs 354.0 |

The naive variants are one-line-to-few-line modifications of the reference, not
strawmen: each removes exactly the numerical device or contract clause that the
question targets. The evidence column is the first observed mismatch from the final
run, except that Q13 also reports the count of mismatching windows and Q14 reports both
observed failure modes.

## Source map

Line numbers refer to the read-only REPRO tree. The C tasks are ports or reductions
of the cited routine; the Python routines are the specification of the estimator.

| ID | Source under `REPRO/src/repro` | What is borrowed |
|---|---|---|
| 01 | `native/trackc_oscillator_v1.cpp:500-519`, `:536-541`; `eval_m0_cached_dof` `:26-60` | rotation of the (x, x*) covariance block, AR(1) scaling of eta, additive q, and `S = H P' H^T + w_wn` |
| 02 | `native/10_fullspan_spectral_kernel.cpp:426-454` | Gram entries `a,b,d`, projections `gc,gs`, `rss0`, and the `(d gc^2 - 2 b gc gs + a gs^2)/det` partial R² with clipping |
| 03 | `core/channel_core.py:120-121` | linear (type-7) quantile interpolation used for HRp10 |
| 04 | `core/fusion.py:201-203`, `core/bootstrap.py:550` | sample variance/covariance with `ddof=1` over finite aligned pairs |
| 05 | `core/fullspan.py:24-70` | resultant length, `Z = R^2/n`, rationalized Rayleigh p-value, circular mean |
| 06 | `core/spectra.py:310-355` | exact integer-lag pair grouping and pair-count-normalised autocovariance |
| 07 | `native/10_fullspan_spectral_kernel.cpp:514-527` | endpoint positive part and trapezoidal band excess divided by band width |
| 08 | `native/10_fullspan_spectral_kernel.cpp:529-553` | weight-averaged period and two-pass weighted spread |
| 09 | `native/10_fullspan_spectral_kernel.cpp:990-1016` | closed-form symmetric 3x3 eigenvalue trigonometric solution |
| 10 | `core/spectra.py:300-356` | Bartlett weights, lag cosine transform, `r0` normalisation, nonnegative clamp |
| 11 | `native/trackc_oscillator_v1.cpp:597-629` | mean amplitude, population CV, epoch-0 coherent phasor, concentration |
| 12 | `native/trackc_oscillator_v1.cpp:44-56`; `10_fullspan_spectral_kernel.cpp:251` | scalar Kalman gain, posterior variance, Joseph-form identity; the inverse map is an extension |
| 13 | `core/fusion.py:201-203` | `ddof=1` covariance semantics; the sliding add/remove form is an extension, no rolling routine exists in the sources |
| 14 | `core/fusion.py:177-221` | short-lag differences, `sqrt(dt)` standardisation, Grubbs `cov(de,diff)/var(diff)`, single-lane fallback and 0.5 default |
| 15 | `native/trackc_oscillator_v1.cpp:468-600` | scalar backward RTS recursion, gap-dependent `a=phi^gap`, `J=a Pf/Ppred`, terminal seed |

## Test design notes

- Q01 folds the full 3x3 rotation but only needs row `H=[1,0,1]`. The test includes
  diagonal-only, pure rotation (`c=0`), `a=0`, zero covariance, 1e150/1e-150
  scalings, and a cancellation case (`S ~ 0.5` with `max|P| ~ 1e6`) that pins the
  `1e-13*max|P|` absolute floor: pure relative 1e-12 is unmeetable there, since
  valid evaluation orders differ by ~1e-10 absolute at that scale.
- Q02 uses non-uniform day grids up to 1e6, a constant series, the Nyquist sign
  pattern, a 1e150 sinusoid, and n=0,1,2.
- Q03 covers empty input, a single value at both endpoints, NaNs and infinities,
  ties, an offset near 1e9 with 1e-3 spacing, and verifies that `x` is unchanged via
  `memcmp`; the second output of each case is the preservation flag.
- Q04's offset cases at 1e12 and 1e150 make the raw-sum formula lose all variance
  digits; the naive variant confirms the failure.
- Q05 includes uniform angles, a tightly concentrated cluster, 50000 golden-ratio
  angles (the `n*n` overflow), an offset of 1e6 radians, and nonfinite entries.
- Q06 uses repeated days, random sorted days, 20000 points with lags 1..64, and
  alternating 1e100 values. Counts are checked as exactly as the means.
- Q07 takes the positive part at every endpoint, so a segment with a negative
  endpoint adjacent to a positive one is the discriminating case; invalid ranges
  must return NaN.
- Q08's large-period case is constructed as `f = 1/(1e9 - k*0.37)`, giving periods
  near 1e9 with a one-day spread. `f` is stored, not `T`, so the input itself does
  not hide the cancellation.
- Q09 includes diagonal, repeated eigenvalues, nearly equal pairs at both ends of
  the spectrum (splits 1e-7, 1e-9, 1e-10 at the minimum, 1e-10 at the maximum),
  a nearly singular well-separated minimum, rank-one, all-zero, 1e-150 and 1e150
  scalings, and an indefinite rotated matrix. The reference scales by `max|A_ij|`
  before the trigonometric solve. The tolerance is the union
  `max(1e-12*|exact|, 1e-13*max|A_ij|)`: a nearly singular minimum of order
  1e-10*scale needs the absolute floor, and a pure relative rule is unmeetable
  there (double rounds the splitting invariant away entirely).
- Q10 exercises constant, alternating, sparse-day, n=1, 1e150, and L=1 inputs,
  plus an even-`L` alternating case with `f = 4e-5` tuned so the Bartlett sum
  nearly cancels `r0` (`p ~ 9.5e-8`): the residue is implementation-order
  dependent at ~1e-15 absolute, which pins the 1e-11 absolute floor of the
  union tolerance. The reference divides by the pair count, as the source does;
  the naive divides by n.
- Q11 includes a pure tone, amplitude/phase modulation, zero amplitude, a 1e154
  common scale, a 1e9 time offset, and n=0.
- Q12 reconstructs inputs by forward filtering with `R=1.3` and
  `delta = 1e-3 ... 1e-12`, so `R-P` is small but exactly representable. Expected
  values come from 80-digit arithmetic on the stored doubles. Invalid `P >= R`,
  `R <= 0`, and nonfinite inputs must yield NaNs.
- Q13 uses windows of 2, 3, 5, 10, and 64 over offsets near 1e9 with 1e-3 spread,
  a 1e150 offset case, and two cases that pin the absolute floor: near-zero window
  covariances (a pure-relative contract is unmeetable there), and a phase-revisit
  case where `y` returns to its start value so the local product scale collapses
  while the rolling state still carries noise from O(n) past slides. The reference
  removes the first point's offset before the add/remove recursion and rebuilds the
  accumulator state every `w` slides; the naive raw-sum variant produces thousands
  of wrong windows.
- Q14 includes gaps of 1, 2, 3, zero-gap duplicates, sparse overlap (forced
  fallback), identical lanes (zero `var(diff)` fallback), a 1e7 offset, a
  lockstep-gain case that pins the fallback gating (29 pairs with
  `var(diff) ~ 1e-11`: the fallback weight differs from 0.5 by 5e-6), and a
  two-standardized-diff case that pins the three-pair floor of the lane
  variances. A varied-gap case is essential: with all gaps equal to one,
  omitting `sqrt(dt)` is invisible.
- Q15 uses n=0,1, a constant filtered sequence, a simulated 300-point AR(1) path
  with random gaps, `phi = 1-1e-12` with gaps of 1e9, `phi=0`, zero prior
  variances, and 1e150 magnitudes. The reference computes `a` as `exp(gap*log(phi))`
  and `1-a^2` as `-expm1(2*gap*log(phi))` to avoid cancellation near `phi=1`.

## Revision pass (adversarial review)

An execution-based review re-derived every oracle independently, stress-tested the
reference solutions against the written contracts, and fixed the defects below. All
15 questions pass after the revisions; case counts above include the added pinning
cases.

- Q01/Q02/Q10 (spec text): the printed tolerances were piecewise or pure-relative
  while the harness applies the union `max(atol, rtol*|exact|)`. `questions.md` now
  states the union form for all three. Q01 and Q10 gained cases where the union
  floor is necessary (the reference solution itself exceeds a pure-relative rule on
  them); for Q02 the Gram condition number stays bounded on all reachable grids, so
  the sync there is textual only.
- Q09 (reference solver + tolerance + cases): the original double-precision
  trigonometric solver cannot resolve nearly equal eigenvalue pairs. Every route to
  the cluster splitting goes through a small difference of O(1) invariants
  (`t = 1 - r`, `4p^6 - d^2`, `S^2 - 4P`), which double cannot hold. The solver now
  carries those invariants in double-double arithmetic (verified against 50-digit
  `mpmath` and exact rational arithmetic: relative error ~1e-33 on the invariant
  chain; 168003-case randomised stress at 100x tolerance margin). Two silent
  accuracy bugs were found on the way: multiplying a dd value by `fl(1/3)` /
  `fl(1/6)` injects a ~half-ulp relative bias (a non-power-of-2 constant is not
  exact; uniform relative error `e` in the invariants shifts `r` by `-3e`
  absolutely and does not cancel), fixed by dividing with `dd_div` by the exact
  integer; and `dd_sqrt` produced NaN at zero input, fixed by a guarded branch.
  The old tiered tolerance (pure relative 1e-12 when `|emin|` exceeds
  1e-12*scale) was unachievable for near-singular minima; the contract is now the
  union `max(1e-12*|exact|, 1e-13*max|A_ij|)`, with cluster and near-singular
  cases pinning it.
- Q12: re-verified by execution against the 80-digit oracle; no change.
- Q13 (reference solution + spec): with a large series offset, a rolling Welford
  accumulator carries ~1 ulp of rounding per slide indefinitely. When a series
  revisits its start value the window's local product scale collapses, and 18
  windows of the phase-revisit case exceeded the absolute floor by up to 61x. The
  reference now rebuilds its accumulator state every `w` slides (O(1) amortised),
  bounding the error to O(w) window-local slides (worst observed err/tol 1.3e-4
  after the fix, 168003-case stress on the battery clean). The spec's "do not
  recompute from scratch" clause was removed because it outlawed exactly this
  recovery, and the tolerance sentence now states the harness's union with the
  window-local `lscale` floor explicitly.
- Q14 (oracle): two oracle/spec divergences, both resolved in favour of the
  written spec. (1) The oracle ran the per-series fallback only when fewer than
  five pairs existed; the spec's "otherwise" (and the reference solution) run it
  whenever the main branch does not fire, including >= 5 pairs with
  `var(diff) <= 1e-10`. The lockstep-gain case pins this (fallback weight differs
  from 0.5 by 5e-6; the old oracle returned 0.5). (2) The oracle computed lane
  variances from two pairs; the spec and solution require at least three. The
  two-diff case pins this (old oracle 0.0, spec 0.5).

## Limits

- This is a newly authored set. Unlike `coding-20`, no blind model pilot was run, so
  the medium/hard labels are design intent based on the number and subtlety of the
  numerical requirements, not observed pass rates.
- The oracles are high accuracy but not formally verified: `math.fsum` is
  correctly rounded for the sums used, `eigvalsh` is backward stable, and the Q12
  inverse is evaluated at 80 digits. Agreement therefore demonstrates consistency
  with the written contract, not independent correctness of that contract.
- The checks are targeted, not exhaustive. Q13's sliding recursion is tested at
  selected window lengths and offsets, and the periodic rebuild bounds the
  accumulated-rounding error by construction; behaviour for adversarial
  add/remove sequences beyond those cases is argued analytically, not enumerated.
