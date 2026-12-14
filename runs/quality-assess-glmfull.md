# Blind code-quality assessment — 172 submissions, 21 questions

Scope: `runs/code-quality-blind/{coding-20/{01,05,09,12,15,19}, testset2/01..15}/[A-I].py`,
judged blind against the authoritative prompts in `benchmarks/coding-20/prompts.jsonl` and
`benchmarks/testset2/python/prompts.jsonl`. Correctness is assessed by reading, not execution.
Effort figures come from each directory's `meta.json`. Provenance differs systematically: every
local-arm submission is harness-recorded (reliable); every remote-arm submission is self-reported
(wall values are frequently round numbers — 10, 12, 15, 30, 420, 600 s — so treat remote effort as
approximate). Arm classes: `loc-11` = 10.98 GB GGUF, 11.0–11.3 GB resident; `loc-12` = 11.71 GB
GGUF, 11.5–12.5 GB resident; `api` = remote endpoint, no local model RAM.

## Scoring scheme

Per question with k submissions: ranks 1..k ordered by correctness, then spec fidelity on edge
cases, then clarity/efficiency of the approach. Rank r earns k−r+1 points; a tied group shares
the average of the points its ranks span. A label absent from a question earns nothing there.
The league table reports raw points and % of each label's available maximum (Σk over questions
attended), because attendance varies from 17 to 21 questions. Token burn informs the effort
annotation only; it earns no quality points (vectorized-vs-loop structure does, as part of clarity).

---

## coding-20/01 — ages (k=9)

Spec requires a **tuple** of three integer ages. D returns a list; H returns a list and clamps
ages to ≥0 (legal negative ages broken). The other seven are correct and indistinguishable.

**Ranking:** A B C E F G I (tie, 6) > D (2) > H (1)

- A — none; low, efficient (api, 350 t, 1 r)
- B — none; low, efficient (api, 900 t, 3 r)
- C — none; low, efficient (api, 140 t, 2 r)
- D — interface (list instead of required tuple); high, wasted (loc-11, 7.4k t, 5 r)
- E — none; low, efficient (api, 400 t, 1 r)
- F — none; mid, efficient (api, 2.6k t, 1 r)
- G — none; high, effortful (loc-11, 5.0k t, 4 r)
- H — interface + spec (list; age clamped to ≥0); high, wasted (loc-12, 8.7k t, 3 r)
- I — none; mid, efficient (loc-12, 2.8k t, 4 r)

## coding-20/05 — se (k=9)

All nine correct with the same (X@V)·X / clip / sqrt pattern. No quality separator; 9-way tie
(5 each). D is the most efficient local run (964 t, 2 r, 17.9 s); F cheapest overall.

**Ranking:** 9-way tie (5)

- A — none; low, efficient (api, 250 t)
- B — none; mid, effortful (loc-11, 1.6k t, 4 r)
- C — none; mid, efficient (loc-11, 1.3k t, 3 r)
- D — none; mid, efficient (loc-12, 964 t, 2 r)
- E — none; low, efficient (api, 700 t)
- F — none; low, efficient (api, 130 t)
- G — none; mid, effortful (loc-12, 1.5k t, 4 r)
- H — none; low, efficient (api, 900 t)
- I — none; low, efficient (api, 300 t)

## coding-20/09 — power (k=9)

All nine correct, scalar-rss handling included. B and C add input validation and the clearest
docstrings; D's symmetry assumption on G is spec-guaranteed (fine).

**Ranking:** B C (8.5) > A D E F G H I (tie, 4)

- A — none; low, efficient (api, 400 t, 2 r)
- B — none; low, efficient (api, 230 t, 2 r)
- C — none; high, effortful (loc-11, 10.0k t, 7 r; validation + clarity edge)
- D — none; mid, efficient (loc-12, 4.9k t, 4 r)
- E — none; high, effortful (loc-11, 12.8k t, 8 r)
- F — none; high, effortful (loc-12, 10.2k t, 7 r)
- G — none; low, efficient (api, 300 t, 1 r)
- H — none; mid, effortful (api, 3.2k t, 2 r)
- I — none; low, efficient (api, 900 t, 3 r)

## coding-20/12 — spectrum (k=9)

A is fully vectorized with no Python loop and got it in one round. G and H correct and clean;
B–E correct but loop-based. I adds an absolute singular-value floor beside the spec's
strictly-relative 1e-10 rule (over-engineered deviation). F crashes (sv[0] on empty) on the
spec-required rank-zero case.

**Ranking:** A (9) > G H (7.5) > B C D E (4.5) > I (2) > F (1)

- A — none; low, efficient (api, 1.2k t, 1 r; fully vectorized)
- B — none; low, effortful (api, 900 t, 3 r/8 e)
- C — none; high, effortful (loc-11, 10.1k t, 9 r)
- D — none; high, effortful (loc-11, 14.7k t, 7 r)
- E — none; high, effortful (loc-12, 13.5k t, 7 r)
- F — robustness (rank-zero crash; spec says handle rank zero); mid, wasted (api, 4.2k t, 2 r/6 e)
- G — none; low, efficient (api, 360 t, 2 r)
- H — none; high, effortful (loc-12, 7.7k t, 7 r)
- I — spec-reading (extra absolute floor beside the relative rule); mid, wasted (api, 4.0k t, 7 r)

## coding-20/15 — reml (k=9)

Eight correct on the same Cholesky-whitening + QR scheme; D's single stacked solve is the
elegant variant; B/E use a clamped difference-of-norms residual (acceptable). I **subtracts**
the fixed-effect log-determinant term the spec requires included — sign error, wrong output.

**Ranking:** D (9) > A B C E F G H (tie, 5) > I (1)

- A — none; high, effortful (loc-12, 5.5k t, 4 r)
- B — none; mid, efficient (loc-12, 4.3k t, 2 r)
- C — none; low, efficient (api, 450 t, 1 r)
- D — none; mid, efficient (api, 1.5k t, 4 r; stacked solve)
- E — none; high, effortful (loc-11, 9.9k t, 5 r)
- F — none; low, efficient (api, 450 t, 1 r)
- G — none; low, efficient (api, 190 t, 2 r)
- H — none; mid, effortful (api, 3.4k t, 2 r)
- I — spec-reading (sign error on fixed-effect determinant term; Python-loop solver); high, wasted (loc-11, 6.4k t, 3 r)

## coding-20/19 — bands (k=9)

All nine correct. Only recorded separator: D wraps the numerically risky path in an errstate
guard; A hand-rolls the type-7 percentile correctly (more code, no quality gain); G is the best
local run (2.5k t, 43.6 s).

**Ranking:** D (9) > A B C E F G H I (tie, 4.5)

- A — none (hand-rolled type-7, verified correct); mid, effortful (loc-11, 4.0k t, 3 r)
- B — none; low, efficient (api, 450 t, 2 r)
- C — none; mid, effortful (loc-12, 3.9k t, 5 r)
- D — none (errstate guard); mid, efficient (api, 1.5k t, 4 r)
- E — none; low, efficient (api, 240 t, 2 r)
- F — none; low, efficient (api, 450 t, 1 r)
- G — none; mid, efficient (loc-12, 2.5k t, 3 r)
- H — none; mid, efficient (api, 2.4k t, 1 r)
- I — none; high, effortful (loc-11, 5.1k t, 7 r)

---

## testset2/01 — boot_indices (k=9)

G scatters each cell's draws into contiguous output columns instead of each position's own
columns, so "column j holds a draw from position j's cell" fails for unsorted inputs — real
bug. B and E vectorize the whole construction with lexsort.

**Ranking:** B E (8.5) > A C D F H I (tie, 4.5) > G (1)

- A — none; mid, efficient (loc-11, 3.0k t, 3 r)
- B — none; low, efficient (api, 1.2k t, 3 r; lexsort, vectorized)
- C — none; mid, efficient (api, 2.2k t, 1 r)
- D — none; high, effortful (loc-12, 10.0k t, 4 r)
- E — none; low, efficient (api, 600 t, 1 r; lexsort, vectorized)
- F — none; low, efficient (api, 250 t, 2 r)
- G — spec-reading (scatter into contiguous columns); high, wasted (loc-11, 9.9k t, 4 r)
- H — none; high, effortful (loc-12, 5.8k t, 5 r)
- I — none; low, efficient (api, 500 t, 2 r)

## testset2/02 — ar1_profile (k=9)

All nine pass. Numerics separate them: F and D use exact power-of-two scaling (frexp/ldexp)
plus the stable first-difference residual, vectorized; G stable max-scaling; C logsumexp.
A/B/H form the residual directly — cancellation risk as phi→1 at the 1e-12 tolerance (passed,
fragile); I adds a Python loop; E's Dekker/FMA machinery never addresses the dominant error
source (rounding of q itself) — elaborate misdirection.

**Ranking:** F D (8.5) > G C (6.5) > A B H (4) > I (2) > E (1)

- A — numerical-stability (minor; direct residual); mid, efficient (api, 3.0k t, 2 r)
- B — numerical-stability (minor); low, efficient (api, 330 t, 2 r)
- C — none (logsumexp); low, effortful (api, 800 t, 3 r, 720 s self-reported)
- D — none (frexp/ldexp); mid, efficient (api, 3.5k t, 4 r)
- E — style-only (misdirected FMA machinery); high, wasted (loc-12, 15.4k t, 9 r)
- F — none (frexp/ldexp); mid, efficient (api, 1.8k t, 2 r)
- G — none (max-scaling); high, effortful (loc-12, 14.9k t, 9 r)
- H — numerical-stability (minor); high, effortful (loc-11, 19.9k t, 8 r — heaviest here)
- I — numerical-stability (minor) + style (Python loop); high, effortful (loc-11, 8.2k t, 7 r)

## testset2/03 — paired_diff (k=9)

All nine return the correct tuple with ValueError validation. The spec says percentiles ignore
NaN **only**: B, E, F, I keep ±inf (spec-exact); A, D, G, H pre-filter isfinite and silently
drop ±inf from the percentiles (wrong whenever inf reaches a kept row). C is fully vectorized
and warning-free but maps an all-inf kept column to NaN instead of inf. I is the simplest
spec-exact form.

**Ranking:** I (9) > B E F (7) > C (5) > A D G H (2.5)

- A — spec-reading (drops ±inf); high, effortful (loc-12, 10.2k t, 5 r)
- B — none; high, effortful (loc-11, 12.1k t, 8 r)
- C — robustness (all-inf column → NaN); mid, efficient (api, 2.2k t, 1 r)
- D — spec-reading (drops ±inf); high, effortful (loc-12, 7.0k t, 7 r)
- E — none; low, efficient (api, 700 t, 1 r)
- F — none; mid, efficient (api, 2.2k t, 3 r)
- G — spec-reading (drops ±inf); high, effortful (loc-11, 8.6k t, 7 r)
- H — spec-reading (drops ±inf); low, efficient (api, 300 t, 3 r)
- I — none; low, efficient (api, 500 t, 1 r; simplest)

## testset2/04 — rcs_d2 (k=9)

All nine correct (clamp to d, exact zeros outside [k0, d], NaN/inf→NaN, empty/singleton safe).
B and D use the algebraic simplification (c−u)(d−x)/(d−c) — cleanest; E/F/G carry the best
docstrings.

**Ranking:** B D (8.5) > E F G (6) > A C H I (2.5)

- A — none; high, effortful (loc-11, 12.0k t, 8 r)
- B — none; low, efficient (api, 600 t, 1 r)
- C — none; low, efficient (api, 280 t, 2 r)
- D — none; mid, effortful (api, 2.5k t, 4 r)
- E — none; mid, effortful (api, 2.8k t, 2 r, 420 s)
- F — none; low, efficient (api, 450 t, 2 r)
- G — none; high, effortful (loc-12, 5.9k t, 5 r)
- H — none; high, effortful (loc-12, 7.8k t, 4 r)
- I — none; high, effortful (loc-11, 8.0k t, 6 r)

## testset2/05 — bt_spectrum (k=9)

All nine correct (exact-lag pair means, empty lag → 0, g0 + 2Σ(1−k/(L+1)) g_k cos, n=0→NaN,
n=1→e[0]², no n×n). Separator is lag-pair enumeration: B/D/F/G/I vectorize with searchsorted;
A/C/E/H build per-lag dicts in loops.

**Ranking:** B D F G I (7) > A C E H (2.5)

- A — none; mid, effortful (loc-12, 4.5k t, 3 r)
- B — none; low, efficient (api, 450 t, 1 r)
- C — none; mid, effortful (loc-11, 4.6k t, 4 r)
- D — none; mid, efficient (api, 1.8k t, 1 r)
- E — none; mid, effortful (loc-11, 5.7k t, 3 r)
- F — none; low, efficient (api, 320 t, 2 r)
- G — none; mid, efficient (api, 1.6k t, 3 r, 20 s)
- H — none; mid, effortful (loc-12, 4.8k t, 3 r)
- I — none; low, efficient (api, 700 t, 1 r)

## testset2/06 — band_counts (k=8)

All eight correct (searchsorted half-open bands, female/male columns, both-positive mask,
non-finite and out-of-range ignored). No quality separator; patterns differ only in bincount
vs add.at and docstring coverage.

**Ranking:** 8-way tie (4.5)

- A — none; low, efficient (api, 900 t, 3 r; np.add.at)
- B — none; mid, efficient (api, 1.4k t, 1 r; documented)
- C — none; low, efficient (api, 450 t, 1 r)
- E — none; mid, efficient (loc-11, 4.7k t, 3 r)
- F — none; mid, efficient (loc-11, 4.9k t, 3 r)
- G — none; low, efficient (api, 240 t, 2 r — cheapest here)
- H — none; mid, effortful (loc-12, 3.4k t, 4 r)
- I — none; low, efficient (api, 400 t, 2 r; bincount + docstring)

## testset2/07 — window_starts (k=8)

All eight correct greedy 180-day windowing. D and G vectorize the block/count checks; A does
per-candidate binary searches with documented O(n log n)/O(1); the rest scan in loops.

**Ranking:** D G (7.5) > A (6) > B C E F I (3)

- A — none; mid, efficient (loc-11, 3.6k t, 3 r)
- B — none; mid, effortful (loc-11, 4.4k t, 5 r)
- C — none; mid, efficient (api, 1.5k t, 1 r)
- D — none; low, efficient (api, 600 t, 2 r; vectorized)
- E — none; low, efficient (api, 290 t, 2 r)
- F — none; low, efficient (api, 450 t, 1 r)
- G — none; low, efficient (api, 1.0k t, 3 r; vectorized)
- I — none; mid, efficient (loc-12, 2.0k t, 3 r)

## testset2/08 — adjust_pvalues (k=8)

All eight correct BH (right-to-left min-accumulate) and Holm (max-accumulate), capped at 1,
NaN-preserving, ties equal. A is the fully vectorized double-accumulate form.

**Ranking:** A (8) > B C D F G H I (4)

- A — none; mid, efficient (api, 1.8k t, 1 r; vectorized accumulates)
- B — none; high, effortful (loc-12, 11.5k t, 8 r)
- C — none; high, effortful (loc-11, 12.8k t, 7 r)
- D — none; low, efficient (api, 300 t, 2 r)
- F — none; low, efficient (api, 1.2k t, 3 r)
- G — none; high, effortful (loc-11, 19.0k t, 10 r/9 e — heaviest here)
- H — none; low, efficient (api, 550 t, 2 r)
- I — none; low, efficient (api, 500 t, 1 r)

---

## testset2/09 — rts_smooth (k=7)

Spec mandates a Kalman filter + RTS smoother with Joseph updates. A implements exactly that,
with expm1-based process noise and log-phi powers — the careful form. B/D/F/H/I are correct
standard filters (D computes var·(1−q²) directly instead of −expm1(2·dt·log φ): harmless at the
1e-6 tolerance, noted). C's output is mathematically exact, but it discards its own RTS result
and computes mean and variance by dense n×n Gaussian conditioning built with triple Python
loops — violates the required method and is O(n³)/O(n²) for an O(n) problem.

**Ranking:** A (7) > B D F H I (4) > C (1)

- A — none; high, effortful (loc-12, 18.3k t, 9 r; expm1/log-phi care)
- B — none; low, efficient (api, 1.2k t, 1 r)
- C — spec-reading + resource (dense conditioning replaces required RTS; O(n³) loops); high, wasted (loc-11, 38.1k t, 908 s — heaviest run of the bundle)
- D — numerical-stability (minor; direct 1−q²); high, effortful (loc-11, 11.9k t, 7 r)
- F — none; high, effortful (api, 5.2k t, 4 r/10 e — remote struggler)
- H — none; mid, effortful (api, 1.4k t, 5 r/12 e, 1500 s self-reported)
- I — none; low, efficient (api, 420 t, 3 r)

## testset2/10 — circular_block_draws (k=7)

Six correct. G replaces the required order-by-rel with a rotation trick (searchsorted + wrapped
index order) that equals increasing rel only for starts inside [0, span); the spec constrains
nothing about start values, so out-of-range starts get mis-ordered segments. A sorts by rel
explicitly and is fully general.

**Ranking:** A B E F H I (tie, 4.5) > G (1)

- A — none; mid, effortful (loc-11, 7.6k t, 2 r; explicit rel sort)
- B — none; low, efficient (api, 1.1k t, 1 r)
- E — none; low, efficient (api, 500 t, 2 r/5 e)
- F — none; low, efficient (api, 380 t, 3 r)
- G — spec-reading (ordering wrong for starts outside [0, span)); mid, wasted (api, 2.2k t, 2 r/5 e)
- H — none; high, effortful (loc-12, 13.1k t, 6 r)
- I — none; high, effortful (loc-11, 14.3k t, 9 r)

## testset2/11 — reml_subspace_nll (k=7)

All seven correct and none forms an n×n matrix. B/C/E/H apply the banded AR recurrence to the
r columns (O(n·r)); A/F/G use blocked O(n²) products.

**Ranking:** B C E H (5.5) > A F G (2)

- A — none (blocked O(n²)); high, effortful (loc-11, 9.6k t, 7 r)
- B — none (recurrence); low, efficient (api, 1.0k t, 1 r)
- C — none (recurrence); high, effortful (api, 6.0k t, 5 r/12 e, 1500 s — remote struggler)
- E — none (recurrence); high, effortful (loc-11, 16.0k t, 6 r)
- F — none (blocked O(n²)); low, efficient (api, 450 t, 1 r)
- G — none (blocked O(n²)); mid, efficient (loc-12, 3.4k t, 4 r)
- H — none (recurrence); low, efficient (api, 400 t, 2 r)

## testset2/12 — supplier_weight (k=7)

All seven correct. A is the compact vectorized diff-based form.

**Ranking:** A (7) > B C E F G I (3.5)

- A — none; low, efficient (api, 280 t, 2 r)
- B — none; high, effortful (loc-11, 8.6k t, 6 r)
- C — none; mid, efficient (loc-12, 3.2k t, 3 r)
- E — none; low, efficient (api, 600 t, 1 r)
- F — none; mid, efficient (loc-11, 3.9k t, 3 r)
- G — none; low, efficient (api, 450 t, 2 r)
- I — none; mid, effortful (api, 1.8k t, 2 r/4 e, 420 s)

## testset2/13 — q_band (k=7)

All seven correct (band selection, trapezoid/delta_f integral, ddof=1 bootstrap SE,
(1+#{rep≥q})/(b+1) p-value, degenerate → NaN). No quality separator.

**Ranking:** 7-way tie (4)

- A — none; low, efficient (api, 260 t, 2 r)
- C — none; high, effortful (loc-12, 6.0k t, 6 r)
- D — none; mid, efficient (api, 1.5k t, 2 r/3 e)
- E — none; low, efficient (api, 600 t, 1 r)
- F — none; low, efficient (api, 450 t, 1 r/2 e)
- H — none; high, effortful (loc-11, 12.9k t, 6 r)
- I — none; mid, effortful (loc-11, 4.5k t, 4 r)

## testset2/14 — peak_refine (k=7)

The spec explicitly allows monotone **decreasing** freqs. B's vertex acceptance test
(`vertex < x0 or vertex > x2`) assumes increasing order, so every valid refinement on a
decreasing grid falls back to the grid period — real bug on spec-legal inputs, after 9 rounds.
A handles both orders via min/max bounds with a LinAlgError fallback.

**Ranking:** A (7) > D E G H I (4) > B (1)

- A — none; mid, efficient (loc-12, 5.1k t, 3 r)
- B — spec-reading (assumes increasing freqs; fails decreasing grids); high, wasted (loc-11, 10.9k t, 9 r)
- D — none; high, effortful (loc-11, 8.2k t, 6 r)
- E — none; mid, efficient (api, 1.6k t, 2 r/3 e)
- G — none; low, efficient (api, 260 t, 2 r)
- H — none; low, efficient (api, 900 t, 2 r)
- I — none; low, effortful (api, 500 t, 3 r/7 e)

## testset2/15 — ols_hc3 (k=7)

All seven correct (Cholesky-based, leverage clipped to [0, 0.99], symmetric cov, int df).
Spec: obtain (X'X)⁻¹ from Cholesky "rather than an explicit inverse". C and G only ever solve
against operands (never form the inverse) and are the most compact; A likewise via a small
helper. B hand-rolls triangular solves in Python loops (correct, slow). D and E form the full
inverse matrix via triangular solves against eye(p) — satisfies the letter, not the spirit;
E's docstring even claims no explicit inverse is formed. F builds the inverse column-by-column
in a Python loop — same gray zone plus the least efficient structure.

**Ranking:** C G (6.5) > A (5) > B (4) > D E (2.5) > F (1)

- A — none; mid, efficient (loc-12, 3.8k t, 3 r)
- B — style-only (hand-rolled O(p²) loops); high, effortful (loc-11, 7.1k t, 3 r)
- C — none; low, efficient (api, 500 t, 1 r, 10 s)
- D — spec-reading (gray; forms explicit inverse via solves); low, efficient (api, 400 t, 1 r)
- E — spec-reading (gray; explicit inverse, docstring claims otherwise); mid, effortful (api, 2.0k t, 3 r/5 e, 600 s)
- F — spec-reading (gray) + style (loop-built inverse); mid, effortful (loc-11, 3.7k t, 3 r)
- G — none; low, efficient (api, 290 t, 2 r)

---

## League table

Sorted by % of available maximum (attendance differs: 17–21 questions).

| Label | Att. | Max | Points | % | Serious defects | Mistake profile |
|---|---|---|---|---|---|---|
| D | 17 | 143 | 90.5 | 63.3 | 1 (c20/01 interface) | + spec-reading ×1 gray (t2/15), numerical-stability ×1 minor (t2/09) |
| B | 20 | 165 | 102.5 | 62.1 | 1 (t2/14 decreasing grids) | + numerical-stability ×1 minor (t2/02) |
| A | 21 | 172 | 104.5 | 60.8 | 0 | spec-reading ×1 (t2/03 inf), numerical-stability ×1 minor (t2/02) |
| G | 19 | 158 | 88.0 | 55.7 | 2 (t2/01 scatter; t2/10 starts edge) | — |
| C | 19 | 158 | 86.5 | 54.7 | 0 (t2/09 method violation, output exact) | spec-reading ×1 (t2/09), robustness ×1 (t2/03) |
| E | 19 | 157 | 85.5 | 54.5 | 0 | spec-reading ×1 gray (t2/15), style-only ×1 (t2/02 FMA) |
| F | 20 | 165 | 89.0 | 53.9 | 1 borderline (c20/12 rank-zero crash) | + spec-reading ×1 gray (t2/15), style-only ×1 (t2/15 loops) |
| I | 19 | 158 | 79.0 | 50.0 | 1 (c20/15 sign error) | + spec-reading ×1 minor (c20/12), numerical-stability ×1 minor (t2/02), style-only ×1 (t2/02) |
| H | 18 | 150 | 73.5 | 49.0 | 1 (c20/01 interface + clamp) | + spec-reading ×1 (t2/03 inf), numerical-stability ×1 minor (t2/02) |

Reading: the top three are within ~2.5 points normalized — indistinguishable given judgment
noise; A is the only label with zero serious defects, while D and B each carry exactly one
(trivial-fix interface slip; single-input-class bug). The mid-pack (G/C/E/F, 53.9–55.7%) also
sits within noise and differs in flaw *type*, not count. The bottom (I, H) is separated by real
correctness failures: the c20/15 sign error and the c20/01 interface+clamp defect.

### Per-label serving RAM (arm mix across attended questions, from meta.json)

- A: 9 api / 6 loc-11 / 6 loc-12 — B: 12 / 6 / 2 — C: 10 / 6 / 3 — D: 9 / 4 / 4 — E: 12 / 5 / 2
- F: 16 api / 3 loc-11 / 1 loc-12 — G: 10 / 4 / 5 — H: 9 / 2 / 7 — I: 11 / 6 / 2

Letters are **not** arm-pure: every letter spans all three serving classes, so per-label rows
pool setups and per-label token/wall totals mix arms and provenance.

### Arm-level comparison (the identity-recoverable cut)

| Arm | Subs | Tokens | Wall (s) | Provenance | Mean pts/sub | Main-path failures |
|---|---|---|---|---|---|---|
| api (remote, 0 GB local) | 98 | 109,190 (~1.1k mean) | 22,279 | all self-reported | 5.16 | 0 |
| loc-11 (10.98 GB GGUF) | 42 | 387,077 (~9.2k mean) | 7,531 | all harness-recorded | 3.76 | 4 (c20/01 D, c20/15 I, t2/01 G, t2/14 B) + t2/09 C method violation |
| loc-12 (11.71 GB GGUF) | 32 | 222,386 (~7.0k mean) | 4,390 | all harness-recorded | 4.23 | 1 (c20/01 H) |

Bundle totals: 172 submissions, 718,653 tokens, 34,200 s wall (~9.5 h) — mixed provenance, so
treat remote contributions as approximate. Per-label totals: A 95.5k t / 3,115 s; B 70.2k /
3,364; C 104.6k / 5,282; D 78.8k / 2,421; E 89.0k / 3,700; F 43.8k / 4,553; G 77.5k / 2,934;
H 97.4k / 5,403; I 61.8k / 3,429.

## Verdict

- **Top-vs-bottom separator is correctness and spec fidelity, not effort.** All five main-path
  failures (c20/01 D and H, c20/15 I, t2/01 G, t2/14 B) sit on the local arms; the remote arm
  went 98/98 without one. Among correct submissions the separators were edge-case spec fidelity
  (±inf in t2/03, rank-zero in c20/12, decreasing grids in t2/14, inverse formation in t2/15)
  and numerical form (expm1/frexp/logsumexp versus direct cancellation-prone expressions).
- **Effort does not correlate with quality — if anything, inversely across arms.** The remote
  arm averaged ~1.1k tokens per question against ~7–9k for the local arms yet scored the
  highest mean points per submission (5.16 vs 4.23/3.76). The three heaviest runs of the
  bundle (t2/09 C at 38.1k, t2/02 H at 19.9k, t2/08 G at 19.0k) produced a method violation
  and correct-but-unremarkable code. The remote arm had its own strugglers (t2/09 F 5.2k t/10
  execs, t2/11 C 6.0k t/12 execs, t2/15 E 5 execs), so its cheapness is a central tendency,
  not a guarantee.
- **Quality-per-GB.** loc-11: 90.5% clean at ~11.15 GB resident ≈ 0.081 clean
  submissions/GB; loc-12: 96.9% at ~12.0 GB ≈ 0.081 — identical per-GB; the local arms differ
  in failure count, not memory efficiency. The remote arm's ratio is undefined (0 GB local),
  which is the honest treatment.
- **Remote zero-RAM justification.** meta.json reports "remote API (no local model RAM)";
  nothing is loaded locally, so 0 GB is factually correct for local-memory accounting. The
  corollary: its inference cost exists but is simply not measured in this bundle, and its
  effort figures are self-reported (often round numbers), hence approximate where the local
  arms' figures are harness-recorded.
- **Blinding caveat (accepted).** `serving_ram` exposes the arm behind every submission, so the
  blind letters can be regrouped by serving setup regardless of labeling. Any reader holding
  the arm↔participant mapping could fully de-anonymize; even without it, RAM classes narrow
  each submission to one of three sources. The per-label league above is therefore a pooled
  construct — letters mix arms across questions (F is 16 api / 4 local; H is 7 loc-12 / 11
  other) — and the arm-level table is the closest comparison the data actually supports.

*As of: 2026-12-14 17:29 CET — single blind reading pass; correctness judged by inspection, not execution.*
