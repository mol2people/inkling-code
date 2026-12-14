# Blind code-quality assessment (`runs/code-quality-blind`)

Scoring: **3** = top/tied for best; **2** = upper-middle (correct with minor robustness/style/efficiency concern); **1** = lower-middle (material but narrow defect or clear inefficiency); **0** = clear correctness/interface/algorithmic-contract failure. Mistake classes: `spec-reading`, `interface`, `numerical/stability`, `resource`, `robustness`, `style-only`, or `none` ("no visible flaw from reading"). Effort tiers use reported/recorded tokens (`<1k` low, `1k–6k` mid, `>6k` high) with rounds/wall as context; `H` = harness-recorded, `S` = self-reported (approximate). `efficient` = low/mid effort with good quality; `effortful` = high/mid effort producing good quality; `wasted` = effort spent on a visible defect or no quality gain over concise peers. Label permutations differ by question, so league-table label totals are mechanical aggregates over label slots, not author identities.

## coding-20/01 — Age sensitivity (9 labels)
Ranking: A = B = C = E = F = G = I (3) > D = H (0).
- **A (3):** Correct Gregorian ordinal arithmetic, includes birthday, tuple return, pre-epoch safe; mistake nature: none; effort: low, efficient (350 tok, 1 rnd, 120s S).
- **B (3):** Correct compact date-ordinal implementation returning a tuple; mistake nature: none; effort: low, efficient (900 tok, 3 rnd, 15s S).
- **C (3):** Correct and documented O(1) ordinal implementation, tuple return; mistake nature: none; effort: low, efficient (140 tok, 2 rnd, 135s S).
- **D (0):** Computes correct values but returns a `list` rather than the specified tuple; mistake nature: interface defect; effort: high, wasted (7390 tok, 5 rnd, 173.5s H).
- **E (3):** Correct tuple implementation; Jan-1 age simplification is valid; mistake nature: none; effort: low, efficient (400 tok, 1 rnd, 12s S).
- **F (3):** Correct tuple date-comparison implementation; mistake nature: none; effort: mid, efficient (2600 tok, 1 rnd, 240s S).
- **G (3):** Correct tuple implementation with clear birthday helper; mistake nature: none; effort: mid, efficient (5009 tok, 4 rnd, 111s H).
- **H (0):** Clamps ages with `max(0, age)`, which is wrong for dates before a birthday/birth year; mistake nature: spec-reading defect; effort: high, wasted (8656 tok, 3 rnd, 203.6s H).
- **I (3):** Correct concise tuple implementation, including pre-epoch cases; mistake nature: none; effort: mid, efficient (2773 tok, 4 rnd, 58.7s H).

## coding-20/05 — Pointwise uncertainty (9 labels)
Ranking: B = C = D = F = H (3) > A = E = G = I (2).
- **A (2):** Correct O(np^2) `X @ V` row contraction with clipping; no `n×n`; undocumented; mistake nature: none; effort: low, efficient (250 tok, 1 rnd, 10s S).
- **B (3):** Correct vectorized three-operand contraction, documented complexity; mistake nature: none; effort: mid, efficient (1558 tok, 4 rnd, 32.2s H).
- **C (3):** Correct contraction plus explicit `V` shape validation and clear documentation; mistake nature: none; effort: mid, efficient (1290 tok, 3 rnd, 25.9s H).
- **D (3):** Correct `X @ V` then row dot product, explicit no-`n×n` rationale; mistake nature: none; effort: low, efficient (964 tok, 2 rnd, 17.9s H).
- **E (2):** Correct concise implementation, undocumented; mistake nature: none; effort: mid, efficient (700 tok, 3 rnd, 12s S).
- **F (3):** Correct in-place clip, good complexity/memory documentation; mistake nature: none; effort: low, efficient (130 tok, 2 rnd, 95s S).
- **G (2):** Correct row-sum contraction; no documentation or validation; mistake nature: none; effort: mid, efficient (1468 tok, 4 rnd, 27.3s H).
- **H (3):** Correct `X @ V` implementation with clear complexity doc and in-place clip; mistake nature: none; effort: low, efficient (900 tok, 1 rnd, 150s S).
- **I (2):** Correct `X @ V` contraction; undocumented but clean; mistake nature: none; effort: low, efficient (300 tok, 1 rnd, 180s S).

## coding-20/09 — Harmonic power (9 labels)
Ranking: A = B = C = H (3) > D = E = F = G = I (2).
- **A (3):** Correct batched quadratic form, proper reshape and rss broadcast, documented; mistake nature: none; effort: low, efficient (400 tok, 2 rnd, 240s S).
- **B (3):** Correct full bilinear `einsum`, validates even last dimension and documents complexity; mistake nature: none; effort: low, efficient (230 tok, 2 rnd, 170s S).
- **C (3):** Correct explicit symmetric quadratic form with strong shape validation; mistake nature: none; effort: high, effortful (10041 tok, 7 rnd, 226.4s H; correct but much heavier than needed).
- **D (2):** Correct concise implementation; relies on promised symmetry of `G` and lacks validation/docs; mistake nature: none; effort: mid, effortful (4945 tok, 4 rnd, 95s H).
- **E (2):** Correct quadratic form and rss broadcast; no validation/docs; mistake nature: none; effort: high, effortful (12823 tok, 8 rnd, 271.9s H; no quality gain over low-token peers).
- **F (2):** Correct alternating coefficient extraction and quadratic form; valid scalar/batched rss; undocumented; mistake nature: none; effort: high, effortful (10236 tok, 7 rnd, 201.5s H; no quality gain).
- **G (2):** Correct `G[:, ...]` quadratic form; assumes exactly `(k,2,2)` as specified; undocumented; mistake nature: none; effort: low, efficient (300 tok, 1 rnd, 10s S).
- **H (3):** Correct `einsum` implementation handling scalar/batched rss; documented; mistake nature: none; effort: mid, efficient (3200 tok, 2 rnd, 420s S).
- **I (2):** Correct full bilinear `einsum`; undocumented and assumes `G` shape directly; mistake nature: none; effort: low, efficient (900 tok, 3 rnd, 14s S).

## coding-20/12 — Whitened spectrum (9 labels)
Ranking: A = B = C = G = H (3) > D = E (2) > F = I (1).
- **A (3):** Correct batched solve/SVD over frequencies, rank-zero/`r=0` handled, clips output; mistake nature: none; effort: low, efficient (1200 tok, 1 rnd, 15s S).
- **B (3):** Correct per-frequency whitening/SVD, handles zero energy without warnings, clear docs; mistake nature: none; effort: low, efficient (900 tok, 3 rnd, 900s S; long self-reported wall).
- **C (3):** Correct manual lower-triangular solves, rank-zero handling, documented; slower Python-level solve but sound; mistake nature: none; effort: high, effortful (10129 tok, 9 rnd, 199.1s H).
- **D (2):** Correct per-frequency SVD and zero-energy handling; no clipping and no doc; mistake nature: none; effort: high, effortful (14705 tok, 7 rnd, 325.3s H; overworked for simple result).
- **E (2):** Correct implementation; no explicit `r=0` early return and no clipping; mistake nature: none; effort: high, effortful (13476 tok, 7 rnd, 309.6s H; no quality gain).
- **F (1):** Correct for `r>=1`, but `sv[0]` crashes for rank-zero/empty `Q`; full SVD computes an unnecessary `r×r` `U`; mistake nature: robustness defect; effort: mid, wasted (4200 tok, 2 rnd, 540s S).
- **G (3):** Correct precomputed whitened designs, rank-zero/`r=0` guards, clipped output, documented; mistake nature: none; effort: low, efficient (360 tok, 2 rnd, 260s S).
- **H (3):** Correct looped SVD, zero-size SVD guarded, clipping and clear docs; mistake nature: none; effort: high, effortful (7732 tok, 7 rnd, 150.1s H).
- **I (1):** Adds an unrequested absolute singular-value floor and phase `mod 1` reduction, which can alter threshold/phase edge behavior; mistake nature: numerical/stability defect; effort: mid, wasted (4000 tok, 7 rnd, 68s S).

## coding-20/15 — Restricted likelihood (9 labels)
Ranking: A = C = D = F = G = H (3) > B = E (2) > I (0).
- **A (3):** Correct Cholesky whitening, reduced QR, explicit residual energy, both log determinants, documented; mistake nature: none; effort: mid, efficient (5474 tok, 4 rnd, 104.5s H).
- **B (2):** Formula correct, but residual energy `z_z - qy.qy` can cancel and is only clamped to zero; mistake nature: numerical/stability defect; effort: mid, wasted (4343 tok, 2 rnd, 84.3s H).
- **C (3):** Correct explicit-residual implementation; symmetrizes `V` defensively; concise; mistake nature: none; effort: low, efficient (450 tok, 1 rnd, 10s S).
- **D (3):** Correct stack-solve whitening, reduced QR, explicit residual, concise; mistake nature: none; effort: mid, efficient (1500 tok, 4 rnd, 19s S).
- **E (2):** Formula correct but subtractive residual-energy computation with tolerant clamp; mistake nature: numerical/stability defect; effort: high, wasted (9908 tok, 5 rnd, 186s H).
- **F (3):** Correct whitening/QR and explicit residual; doc's work complexity omits Cholesky's `O(n^3)` term (style-only); mistake nature: style-only issue; effort: low, efficient (450 tok, 1 rnd, 360s S).
- **G (3):** Correct explicit-residual implementation with clear documentation; mistake nature: none; effort: low, efficient (190 tok, 2 rnd, 155s S).
- **H (3):** Correct whitened QR and explicit residual; clear docs; mistake nature: none; effort: mid, efficient (3400 tok, 2 rnd, 420s S).
- **I (0):** Wrong sign on the `log|X^T V^-1 X|` term (`-0.5*logXX`), so the restricted likelihood formula is incorrect; mistake nature: spec-reading defect; effort: high, wasted (6380 tok, 3 rnd, 115.4s H).

## coding-20/19 — Simultaneous bands (9 labels)
Ranking: B = C = D = E = H (3) > A = F = G = I (2).
- **A (2):** Correct filtering, ddof=1 SD, manual type-7 percentile, NaN output; verbose and no doc; mistake nature: none; effort: mid, efficient (4034 tok, 3 rnd, 66.9s H).
- **B (3):** Correct concise implementation using type-7 `np.percentile`, documented; mistake nature: none; effort: low, efficient (450 tok, 2 rnd, 420s S).
- **C (3):** Correct explicit row/column masking, type-7 linear percentile, clear docs; mistake nature: none; effort: mid, efficient (3892 tok, 5 rnd, 81.5s H).
- **D (3):** Correct implementation; suppresses invalid/overflow warnings during subtraction; concise; mistake nature: none; effort: low, efficient (1500 tok, 4 rnd, 26s S).
- **E (3):** Correct vectorized implementation with clear doc; mistake nature: none; effort: low, efficient (240 tok, 2 rnd, 190s S).
- **F (2):** Correct filtering/percentile logic; undocumented and slightly terse; mistake nature: none; effort: low, efficient (450 tok, 1 rnd, 10s S).
- **G (2):** Correct indexing and type-7 percentile; undocumented; mistake nature: none; effort: mid, efficient (2522 tok, 3 rnd, 43.6s H).
- **H (3):** Correct explicit masking/percentile with thorough doc; mistake nature: none; effort: mid, efficient (2400 tok, 1 rnd, 300s S).
- **I (2):** Correct reshape/mask/type-7 implementation; undocumented; mistake nature: none; effort: mid, effortful (5127 tok, 7 rnd, 94.2s H).

## testset2/01 — Stratified index draws (9 labels)
Ranking: A = B = C = D = E = F = H = I (3) > G (0).
- **A (3):** Correct dict grouping, natural key order, ascending positions, one `choice` per cell, proper scattering; mistake nature: none; effort: mid, efficient (2953 tok, 3 rnd, 50.6s H).
- **B (3):** Correct `unique`/`lexsort` grouping preserves value order and index order; scatter correct; mistake nature: none; effort: low, efficient (1200 tok, 3 rnd, 17s S).
- **C (3):** Correct dict grouping with Python-native keys, sorted cells, scatter to positions, documented; mistake nature: none; effort: mid, efficient (2200 tok, 1 rnd, 300s S).
- **D (3):** Correct dict grouping/sorted keys/scattered columns; handles empty; mistake nature: none; effort: high, effortful (10014 tok, 4 rnd, 223.4s H).
- **E (3):** Correct stable `lexsort` grouping, sorted cell order, scatter to positions; mistake nature: none; effort: low, efficient (600 tok, 1 rnd, 12s S).
- **F (3):** Correct Python-list key grouping, sorted cells, scatter; concise; mistake nature: none; effort: low, efficient (250 tok, 2 rnd, 160s S).
- **G (0):** Writes each cell's draws into contiguous columns `out[:, col:col+width]` instead of scattering into that cell's original positions, so columns are wrong whenever cells are interleaved; mistake nature: spec-reading defect; effort: high, wasted (9893 tok, 4 rnd, 212.2s H).
- **H (3):** Correct dict/list grouping, sorted keys, scatter to positions, documented; mistake nature: none; effort: mid, efficient (5750 tok, 5 rnd, 110s H).
- **I (3):** Correct cell dict, sorted order, scatter; handles empty; mistake nature: none; effort: low, efficient (500 tok, 2 rnd, 420s S).

## testset2/02 — Profile AR(1) criterion (9 labels)
Ranking: C = D = F = G (3) > A = B = E = H = I (1).
- **A (1):** Log-domain scaling is sound, but residual uses direct `y_i - q*y_{i-1}`, losing accuracy near `phi=1` when the difference is small; mistake nature: numerical/stability defect; effort: mid, wasted (3000 tok, 2 rnd, 480s S).
- **B (1):** Correct scaling/expm1 logic, but direct residual subtraction suffers cancellation near `phi=1`; mistake nature: numerical/stability defect; effort: low, wasted (330 tok, 2 rnd, 240s S).
- **C (3):** Uses difference form `(y_i-y_{i-1})+(1-q)y_{i-1}`, accurate `1-q`/`1-q^2`, log-sum-exp and `phi=0` handling; correct; mistake nature: none; effort: low, efficient (800 tok, 3 rnd, 720s S).
- **D (3):** Power-of-two scaling, log-domain, `1-q` via `expm1`, difference form near `q>0.5`; robust across magnitude extremes; mistake nature: none; effort: mid, efficient (3500 tok, 4 rnd, 52s S).
- **E (1):** Elaborate FMA residual still forms `q*prev - y_i` with `q` rounded near 1, so cancellation remains; high effort did not secure the stated tolerance; mistake nature: numerical/stability defect; effort: high, wasted (15379 tok, 9 rnd, 304.7s H).
- **F (3):** Difference form, power-of-two scaling, `expm1`/`log1p`, log-domain determinant; correct and concise; mistake nature: none; effort: low, efficient (1800 tok, 2 rnd, 60s S).
- **G (3):** Difference form, `expm1` denominators, log-domain scaling, handles `phi=0` and `n=1`; correct; mistake nature: none; effort: high, effortful (14868 tok, 9 rnd, 303s H).
- **H (1):** Log-domain and expm1 are good, but residual `y_i - q*y_{i-1}` retains near-1 cancellation; mistake nature: numerical/stability defect; effort: high, wasted (19907 tok, 8 rnd, 382.4s H).
- **I (1):** Log-domain loop with expm1 denominators, but direct residual subtraction loses accuracy near `phi=1`; mistake nature: numerical/stability defect; effort: high, wasted (8206 tok, 7 rnd, 143.9s H).

## testset2/03 — Paired draw intervals (9 labels)
Ranking: B = C = D = E = F = H = I (3) > A = G (0).
- **A (0):** Percentile/validation logic is sound, but returns `(lower, upper, n_rows)` (three arrays without `diff`) instead of required `(diff, lo, hi, nb)`; mistake nature: interface defect; effort: high, wasted (10189 tok, 5 rnd, 183.6s H).
- **B (3):** Correct validation/masking/manual type-7 percentile; `NaN` filtering handles all-NaN columns; mistake nature: none; effort: high, effortful (12092 tok, 8 rnd, 223.9s H).
- **C (3):** Correct masks, replaces all-NaN columns before `nanpercentile` to avoid warnings, type-7; mistake nature: none; effort: mid, efficient (2200 tok, 1 rnd, 300s S).
- **D (3):** Correct validation, finite filtering, linear percentiles, no warnings; mistake nature: none; effort: high, effortful (7037 tok, 7 rnd, 127.7s H).
- **E (3):** Correct masks and `nanpercentile` with all-NaN columns excluded; mistake nature: none; effort: low, efficient (700 tok, 1 rnd, 10s S).
- **F (3):** Correct custom type-7 over NaN-sorted columns, suppresses subtraction warnings; mistake nature: none; effort: mid, efficient (2200 tok, 3 rnd, 27s S).
- **G (0):** Computes percentiles correctly but returns `(lower, upper, n_rows)`, omitting `diff` and changing the required tuple order; mistake nature: interface defect; effort: high, wasted (8605 tok, 7 rnd, 130.1s H).
- **H (3):** Correct validation/masks/per-column percentile, suppresses no-warning case by filtering; mistake nature: none; effort: low, efficient (300 tok, 3 rnd, 210s S).
- **I (3):** Correct masks, `nanpercentile` inside warning suppression; type-7 default linear; mistake nature: none; effort: low, efficient (500 tok, 1 rnd, 300s S).

## testset2/04 — RCS second derivative (9 labels)
Ranking: B = C = D = E = F = G = H = I (3) > A (2).
- **A (2):** Correct clamping, non-finite propagation and zero plateau; doc is internally contradictory about non-finite values; mistake nature: style-only issue; effort: high, effortful (12016 tok, 8 rnd, 221s H).
- **B (3):** Correct interval simplification, exact zeros at tails, NaN propagation, concise; mistake nature: none; effort: low, efficient (600 tok, 1 rnd, 10s S).
- **C (3):** Correct full bracket evaluation, clamp, non-finite NaN, empty/singleton support; mistake nature: none; effort: low, efficient (280 tok, 2 rnd, 170s S).
- **D (3):** Correct `[u,c)`/`[c,d)` simplification, zero tails, NaN propagation, concise; mistake nature: none; effort: mid, efficient (2500 tok, 4 rnd, 29s S).
- **E (3):** Correct bracket with explicit finite mask, clamp, exact zero outside `[k0,d]`; mistake nature: none; effort: mid, efficient (2800 tok, 2 rnd, 420s S).
- **F (3):** Correct bracket, NaN propagation through clamp and `where`, empty/singleton support; mistake nature: none; effort: low, efficient (450 tok, 2 rnd, 300s S).
- **G (3):** Correct masking, exact zeros outside `[a,d)`, non-finite overwrite to NaN; mistake nature: none; effort: high, effortful (5869 tok, 5 rnd, 100s H).
- **H (3):** Correct full bracket, clamp, finite mask, exact tail zero; mistake nature: none; effort: high, effortful (7791 tok, 4 rnd, 145.9s H).
- **I (3):** Correct finite-mask/zero-plateau implementation with exact zeros outside `[k0,d)`; mistake nature: none; effort: high, effortful (7968 tok, 6 rnd, 133.1s H).

## testset2/05 — Bartlett spectrum (9 labels)
Ranking: A = B = C = D = E = F = G = H = I (3).
- **A (3):** Correct exact-lag dict pairs, empty/`n=1` handling, no `n×n`; mistake nature: none; effort: mid, efficient (4501 tok, 3 rnd, 79.1s H).
- **B (3):** Correct `searchsorted` lag lookup, vectorized frequencies, documented; mistake nature: none; effort: low, efficient (450 tok, 1 rnd, 240s S).
- **C (3):** Correct dict lag means and vectorized cosine sum; handles `n=0`, `n=1`, `L=0`; mistake nature: none; effort: mid, efficient (4642 tok, 4 rnd, 76.2s H).
- **D (3):** Correct vectorized `searchsorted` pair matching, `n=0`/`L<=0` guards; mistake nature: none; effort: low, efficient (1800 tok, 1 rnd, 240s S).
- **E (3):** Correct dict-based lag means, guards for `n=0`/`L<1`, vectorized spectrum; mistake nature: none; effort: mid, efficient (5666 tok, 3 rnd, 94.8s H).
- **F (3):** Correct reverse-target `searchsorted` pairs, vectorized cosine matrix, documented; mistake nature: none; effort: low, efficient (320 tok, 2 rnd, 205s S).
- **G (3):** Correct integer-date `searchsorted` matching and Bartlett weights; phase `mod 1` is mathematically periodic but a minor numerical choice; mistake nature: none; effort: low, efficient (1600 tok, 3 rnd, 20s S).
- **H (3):** Correct dict lag means and frequency loop; handles `n=0`/`n=1`; mistake nature: none; effort: mid, efficient (4811 tok, 3 rnd, 85.3s H).
- **I (3):** Correct `searchsorted` pair lookup and vectorized cosine sum; mistake nature: none; effort: low, efficient (700 tok, 1 rnd, 12s S).

## testset2/06 — Banded sex counts (8 labels)
Ranking: A = B = C = E = F = G = H = I (3).
- **A (3):** Correct finite/range/sex filtering, `searchsorted`, `add.at`, female/male columns, int64; mistake nature: none; effort: low, efficient (900 tok, 3 rnd, 16s S).
- **B (3):** Correct `bincount` per sex, filtering, documented; mistake nature: none; effort: low, efficient (1400 tok, 1 rnd, 180s S).
- **C (3):** Correct encoded `band*2+col` `bincount`; female col 0/male col 1 correctly mapped; mistake nature: none; effort: low, efficient (450 tok, 1 rnd, 10s S).
- **E (3):** Correct filtering and `bincount`, explicit empty/`p=0` guards and docs; mistake nature: none; effort: mid, efficient (4728 tok, 3 rnd, 91.3s H).
- **F (3):** Correct finite/range/sex filtering and `bincount`, documented; mistake nature: none; effort: mid, efficient (4912 tok, 3 rnd, 90.3s H).
- **G (3):** Correct filtering/bincount with column slices, documented complexity; mistake nature: none; effort: low, efficient (240 tok, 2 rnd, 145s S).
- **H (3):** Correct `add.at` indicator counts, handles empty; mistake nature: none; effort: mid, efficient (3361 tok, 4 rnd, 54.5s H).
- **I (3):** Correct finite/range/sex filtering, bincount, documented; mistake nature: none; effort: low, efficient (400 tok, 2 rnd, 240s S).

## testset2/07 — Repeat windows (8 labels)
Ranking: A = B = C = D = E = F = G = I (3).
- **A (3):** Correct binary-search window/block counts, greedy spacing, empty handling; mistake nature: none; effort: mid, efficient (3560 tok, 3 rnd, 60.8s H).
- **B (3):** Correct greedy scan with spacing check before searches; mistake nature: none; effort: mid, efficient (4420 tok, 5 rnd, 89.4s H).
- **C (3):** Correct `searchsorted` counts and greedy acceptance; handles empty; mistake nature: none; effort: low, efficient (1500 tok, 1 rnd, 180s S).
- **D (3):** Correct vectorized block-edge counts for all candidates then greedy spacing; mistake nature: none; effort: low, efficient (600 tok, 2 rnd, 15s S).
- **E (3):** Correct greedy search-based window/block validation; mistake nature: none; effort: low, efficient (290 tok, 2 rnd, 185s S).
- **F (3):** Correct greedy search-based validation with integer-valued float casting; mistake nature: none; effort: low, efficient (450 tok, 1 rnd, 300s S).
- **G (3):** Correct vectorized candidate block counts then greedy spacing; mistake nature: none; effort: low, efficient (1000 tok, 3 rnd, 28s S).
- **I (3):** Correct greedy search-based validation with zero handled normally; mistake nature: none; effort: mid, efficient (2026 tok, 3 rnd, 36.5s H).

## testset2/08 — Adjusted p-values (8 labels)
Ranking: A = B = C = D = F = G = H = I (3).
- **A (3):** Correct clipping, finite mask, BH suffix-min, Holm prefix-max, original-position restoration; mistake nature: none; effort: low, efficient (1800 tok, 1 rnd, 240s S).
- **B (3):** Correct flattened processing, stable sort, BH/Holm cumulative transforms, output restoration; mistake nature: none; effort: high, effortful (11491 tok, 8 rnd, 205.9s H).
- **C (3):** Correct finite indexing, stable sort, BH/Holm transforms, shape restoration; mistake nature: none; effort: high, effortful (12818 tok, 7 rnd, 263.2s H).
- **D (3):** Correct and documented handling of non-contiguous input and tie values; mistake nature: none; effort: low, efficient (300 tok, 2 rnd, 175s S).
- **F (3):** Correct finite indexing, stable sort, BH/Holm transforms; mistake nature: none; effort: low, efficient (1200 tok, 3 rnd, 20s S).
- **G (3):** Correct transforms plus explicit tie-group representative handling; mistake nature: none; effort: high, effortful (19033 tok, 10 rnd, 368.4s H; overworked for simple result).
- **H (3):** Correct finite/ravel processing, BH/Holm transforms and restoration, documented; mistake nature: none; effort: low, efficient (550 tok, 2 rnd, 420s S).
- **I (3):** Correct finite mask, stable sort, BH/Holm transforms, clipped assignment; mistake nature: none; effort: low, efficient (500 tok, 1 rnd, 10s S).

## testset2/09 — RTS smoother (7 labels)
Ranking: A = B = F = H = I (3) > D (1) > C (0).
- **A (3):** Correct Kalman filter and Joseph-form RTS update, uses `expm1`; `math.log(phi)` is adequate for the specified range and variances are clipped; mistake nature: none; effort: high, effortful (18270 tok, 9 rnd, 389.4s H).
- **B (3):** Correct Joseph-form filter/RTS and `expm1`/`log1p`, handles tiny variances and `phi` near 1; mistake nature: none; effort: low, efficient (1200 tok, 1 rnd, 30s S).
- **C (0):** Forms dense Gaussian conditioning/projectors in O(n^3) time and O(n^2) memory instead of the requested O(n) Kalman/RTS method and discards RTS marginal variance; mistake nature: resource defect; effort: high, wasted (38079 tok, 8 rnd, 908.5s H).
- **D (1):** Uses `1 - q*q` directly, losing precision near `phi ~ 1` where the task specifies `phi` within 1e-13 of 1 and a 1e-6 relative-error bound; mistake nature: numerical/stability defect; effort: high, wasted (11943 tok, 7 rnd, 203.6s H).
- **F (3):** Correct Joseph-form RTS smoother with `expm1` and frequency-domain stability guards; mistake nature: none; effort: mid, efficient (5200 tok, 4 rnd, 900s S).
- **H (3):** Correct Joseph-form filter/RTS with `expm1`/`log1p`, variance clipping, and edge handling for tiny scales; mistake nature: none; effort: low, efficient (1400 tok, 5 rnd, 1500s S).
- **I (3):** Correct compact Joseph-form smoother; computes `omk = R/S` to avoid `1-K` cancellation and uses `expm1`; mistake nature: none; effort: low, efficient (420 tok, 3 rnd, 330s S).

## testset2/10 — Circular block draws (7 labels)
Ranking: A = B = E = F = H = I (3) > G (1).
- **A (3):** Correct modulo-relative selection for arbitrary starts, circular ordering, and row truncation with input preservation; mistake nature: none; effort: high, effortful (7563 tok, 2 rnd, 153.1s H).
- **B (3):** Correct `searchsorted` implementation over doubled offsets with modulo `s % span`, handles wrap and truncation; mistake nature: none; effort: low, efficient (1100 tok, 1 rnd, 15s S).
- **E (3):** Correct custom modulo/selection implementation, orders by `rel`, truncates each row, preserves inputs; mistake nature: none; effort: low, efficient (500 tok, 2 rnd, 420s S).
- **F (3):** Correct `searchsorted` selection with `s % span` and circular concatenation/truncation; mistake nature: none; effort: low, efficient (380 tok, 3 rnd, 260s S).
- **G (1):** Assumes `st` already lies in `[0, span)` via `searchsorted(pos, st)` before circular indexing; valid arbitrary integer starts (negative or `>= span`) can be ordered incorrectly; mistake nature: robustness defect; effort: mid, wasted (2200 tok, 2 rnd, 300s S).
- **H (3):** Correct modulo-based block selection, sorts by circular relative offset, truncates rows; mistake nature: none; effort: high, effortful (13064 tok, 6 rnd, 269.4s H).
- **I (3):** Correct vectorized modulo/circular selection and row truncation with clear guards; mistake nature: none; effort: high, effortful (14325 tok, 9 rnd, 304.2s H).

## testset2/11 — Subspace REML (7 labels)
Ranking: B = C = E (3) > A = F = G = H (2).
- **A (2):** Correct O(n^2 r) blocked computation and linear memory, but quadratic time and manual assembly for `r <= 8` are resource-heavy versus O(n r^2) recurrences; mistake nature: resource defect; effort: high, wasted (9601 tok, 7 rnd, 162.1s H).
- **B (3):** Correct O(n r^2) forward/backward recurrence, handles `phi`, symmetric averaging, Cholesky failure -> inf; mistake nature: none; effort: low, efficient (1000 tok, 1 rnd, 20s S).
- **C (3):** Correct backward/forward recurrence with handling for repeated dates and `phi` boundary behavior; mistake nature: none; effort: mid, efficient (6000 tok, 5 rnd, 1500s S).
- **E (3):** Correct recurrence, special `phi == 0` repeated-date group handling, explicit factor checks, linear memory; mistake nature: none; effort: high, effortful (15982 tok, 6 rnd, 260.2s H).
- **F (2):** Correct blocked O(n^2 r) kernel application but quadratic time where O(n r^2) is available; mistake nature: resource defect; effort: low, wasted (450 tok, 1 rnd, 360s S).
- **G (2):** Correct vectorized block implementation and memory bound, but O(n^2 r) time vs the linear-recurrence requirement/expectation; mistake nature: resource defect; effort: mid, wasted (3352 tok, 4 rnd, 55s H).
- **H (2):** Fast O(n r^2) recurrence, but treats `phi <= 0` as gap weight zero unconditionally, missing `K(0)[i,j]=0^0=1` on repeated dates and failing negative-`phi` validation; mistake nature: robustness defect; effort: low, wasted (400 tok, 2 rnd, 295s S).

## testset2/12 — Noise-ratio weight (7 labels)
Ranking: A = B = C = E = F = G = I (3).
- **A (3):** Correct alignment/min-length filtering, finite mask, gap filter 1..3, ddof=1 variance/covariance and clipping; mistake nature: none; effort: low, efficient (280 tok, 2 rnd, 185s S).
- **B (3):** Correct checks, gap filtering, ddof=1 sample statistics and clipped return; mistake nature: none; effort: high, effortful (8567 tok, 6 rnd, 153.2s H).
- **C (3):** Correct finite/gap filtering, sample covariance/variance with guards, clipping; mistake nature: none; effort: mid, efficient (3175 tok, 3 rnd, 59.9s H).
- **E (3):** Correct concise implementation of all filtering and sample-statistic rules; mistake nature: none; effort: low, efficient (600 tok, 1 rnd, 10s S).
- **F (3):** Correct vectorized finite/gap filtering and ddof=1 statistics, handles short arrays; mistake nature: none; effort: mid, efficient (3903 tok, 3 rnd, 64.5s H).
- **G (3):** Correct alignment and gap filtering with guard for insufficient points, returns clipped ratio or NaN; mistake nature: none; effort: low, efficient (450 tok, 2 rnd, 300s S).
- **I (3):** Correct finite alignment, gap selection, sample variance/covariance and clipping; mistake nature: none; effort: low, efficient (1800 tok, 2 rnd, 420s S).

## testset2/13 — Band power contrast (7 labels)
Ranking: A = C = D = E = F = H = I (3).
- **A (3):** Correct band mask, trapezoidal integral, finite-row filtering, ddof=1 SE and upper-tail p-value; mistake nature: none; effort: low, efficient (260 tok, 2 rnd, 165s S).
- **C (3):** Correct version-compatible trapezoid helper, row filtering, exact formulas and documented complexity; mistake nature: none; effort: high, effortful (6035 tok, 6 rnd, 106.3s H).
- **D (3):** Correct manual trapezoid, row filtering, SE/p-value; handles fewer-than-two rows; mistake nature: none; effort: low, efficient (1500 tok, 2 rnd, 300s S).
- **E (3):** Correct vectorized trapezoid over selected band, finite row filtering and formulas; mistake nature: none; effort: low, efficient (600 tok, 1 rnd, 10s S).
- **F (3):** Correct `np.trapezoid` band integral, finite filtering, SE and p-value; mistake nature: none; effort: low, efficient (450 tok, 1 rnd, 300s S).
- **H (3):** Correct `trapezoid`/`trapz` compatibility, finite filtering and formulas; extra 2-D `P_obs` support does not hurt the specified 1-D path; mistake nature: none; effort: high, effortful (12905 tok, 6 rnd, 256.9s H).
- **I (3):** Correct mask, manual trapezoid, finite-row filtering, SE/p-value; mistake nature: none; effort: mid, efficient (4465 tok, 4 rnd, 69.3s H).

## testset2/14 — Parabolic peak period (7 labels)
Ranking: D = E = G = H = I (3) > A (2) > B (0).
- **A (2):** Fits a raw-frequency Vandermonde system; mathematically correct but less numerically stable/robust than centered closed-form fits for translated or scale-separated frequency grids; mistake nature: numerical/stability defect; effort: mid, wasted (5144 tok, 3 rnd, 104.3s H).
- **B (0):** Assumes increasing frequencies when checking `vertex < x0 or vertex > x2`; for decreasing monotone `freqs`, valid vertices are rejected and the unrefined period is returned; mistake nature: spec-reading defect; effort: high, wasted (10855 tok, 9 rnd, 198.7s H).
- **D (3):** Correct closed-form slopes/quadratic, checks denominator/finite/concavity and min/max vertex bounds, preserves inputs; mistake nature: none; effort: high, effortful (8212 tok, 6 rnd, 158.9s H).
- **E (3):** Correct centered closed-form fit with determinant/concavity/span guards and correct decreasing-frequency handling; mistake nature: none; effort: mid, efficient (1600 tok, 2 rnd, 300s S).
- **G (3):** Correct centered/closed-form implementation with explicit degenerate checks and order-independent min/max bounds; mistake nature: none; effort: low, efficient (260 tok, 2 rnd, 175s S).
- **H (3):** Correct centered formula, finite/concavity checks, min/max frequency interval; handles decreasing grids; mistake nature: none; effort: low, efficient (900 tok, 2 rnd, 30s S).
- **I (3):** Correct centered formula with swap-based span and guards; handles decreasing frequencies; mistake nature: none; effort: low, efficient (500 tok, 3 rnd, 480s S).

## testset2/15 — HC3 sandwich (7 labels)
Ranking: A = B = C = D = E = G (3) > F (2).
- **A (3):** Correct Cholesky triangular solves, symmetric HC3 covariance, leverage clipped to [0,0.99], required outputs; mistake nature: none; effort: mid, efficient (3778 tok, 3 rnd, 68.9s H).
- **B (3):** Correct triangular solvers, Cholesky leverage, clipped weights and symmetric sandwich covariance; mistake nature: none; effort: high, effortful (7118 tok, 3 rnd, 119.1s H).
- **C (3):** Correct least-squares theta, Cholesky-based M, clipped leverage and HC3 covariance; mismatch in solver route (`lstsq`) is harmless for full-rank X; mistake nature: none; effort: low, efficient (500 tok, 1 rnd, 10s S).
- **D (3):** Correct Cholesky solves for theta and inverse action, clipped leverage, meat/cov sandwich and symmetry; mistake nature: none; effort: low, efficient (400 tok, 1 rnd, 240s S).
- **E (3):** Correct Cholesky inverse action, leverage clipping, HC3 covariance and symmetrization; mistake nature: none; effort: mid, efficient (2000 tok, 3 rnd, 600s S).
- **F (2):** Correct HC3 computation, but the helper docstring says it inverts `L^T L` although it correctly applies solves to `L L^T`; repeated per-column solves are also needlessly indirect/style-defective; mistake nature: style-only issue; effort: mid, wasted (3746 tok, 3 rnd, 59.3s H).
- **G (3):** Correct `lstsq` theta, Cholesky-based M, clipped leverage and symmetric HC3 covariance; mistake nature: none; effort: low, efficient (290 tok, 2 rnd, 190s S).

## Per-question metadata (`meta.json`, all fields)

`harness` = `timing_provenance` is `harness-recorded`; `self-report` = `self-reported` (round/approximate and potentially fabricated; treat tokens/wall as unverified). RAM labels preserve the three reported serving classes; `remote API (0 local)` means no local model RAM.

### coding-20/01

| Label | Tokens | Rounds | Execs | Wall (s) | Provenance | Serving RAM |
|---|---:|---:|---:|---:|---|---|
| A | 350 | 1 | 2 | 120 | self-report | remote API (0 local) |
| B | 900 | 3 | 1 | 15 | self-report | remote API (0 local) |
| C | 140 | 2 | 1 | 135 | self-report | remote API (0 local) |
| D | 7390 | 5 | 4 | 173.5 | harness | 11.0-11.3 GB local 10.98 GB |
| E | 400 | 1 | 1 | 12 | self-report | remote API (0 local) |
| F | 2600 | 1 | 1 | 240 | self-report | remote API (0 local) |
| G | 5009 | 4 | 2 | 111 | harness | 11.0-11.3 GB local 10.98 GB |
| H | 8656 | 3 | 2 | 203.6 | harness | 11.5-12.5 GB local 11.71 GB |
| I | 2773 | 4 | 2 | 58.7 | harness | 11.5-12.5 GB local 11.71 GB |

### coding-20/05

| Label | Tokens | Rounds | Execs | Wall (s) | Provenance | Serving RAM |
|---|---:|---:|---:|---:|---|---|
| A | 250 | 1 | 1 | 10 | self-report | remote API (0 local) |
| B | 1558 | 4 | 3 | 32.2 | harness | 11.0-11.3 GB local 10.98 GB |
| C | 1290 | 3 | 2 | 25.9 | harness | 11.0-11.3 GB local 10.98 GB |
| D | 964 | 2 | 1 | 17.9 | harness | 11.5-12.5 GB local 11.71 GB |
| E | 700 | 3 | 1 | 12 | self-report | remote API (0 local) |
| F | 130 | 2 | 1 | 95 | self-report | remote API (0 local) |
| G | 1468 | 4 | 3 | 27.3 | harness | 11.5-12.5 GB local 11.71 GB |
| H | 900 | 1 | 1 | 150 | self-report | remote API (0 local) |
| I | 300 | 1 | 3 | 180 | self-report | remote API (0 local) |

### coding-20/09

| Label | Tokens | Rounds | Execs | Wall (s) | Provenance | Serving RAM |
|---|---:|---:|---:|---:|---|---|
| A | 400 | 2 | 4 | 240 | self-report | remote API (0 local) |
| B | 230 | 2 | 1 | 170 | self-report | remote API (0 local) |
| C | 10041 | 7 | 5 | 226.4 | harness | 11.0-11.3 GB local 10.98 GB |
| D | 4945 | 4 | 2 | 95 | harness | 11.5-12.5 GB local 11.71 GB |
| E | 12823 | 8 | 7 | 271.9 | harness | 11.0-11.3 GB local 10.98 GB |
| F | 10236 | 7 | 6 | 201.5 | harness | 11.5-12.5 GB local 11.71 GB |
| G | 300 | 1 | 1 | 10 | self-report | remote API (0 local) |
| H | 3200 | 2 | 4 | 420 | self-report | remote API (0 local) |
| I | 900 | 3 | 1 | 14 | self-report | remote API (0 local) |

### coding-20/12

| Label | Tokens | Rounds | Execs | Wall (s) | Provenance | Serving RAM |
|---|---:|---:|---:|---:|---|---|
| A | 1200 | 1 | 1 | 15 | self-report | remote API (0 local) |
| B | 900 | 3 | 8 | 900 | self-report | remote API (0 local) |
| C | 10129 | 9 | 8 | 199.1 | harness | 11.0-11.3 GB local 10.98 GB |
| D | 14705 | 7 | 6 | 325.3 | harness | 11.0-11.3 GB local 10.98 GB |
| E | 13476 | 7 | 6 | 309.6 | harness | 11.5-12.5 GB local 11.71 GB |
| F | 4200 | 2 | 6 | 540 | self-report | remote API (0 local) |
| G | 360 | 2 | 1 | 260 | self-report | remote API (0 local) |
| H | 7732 | 7 | 5 | 150.1 | harness | 11.5-12.5 GB local 11.71 GB |
| I | 4000 | 7 | 4 | 68 | self-report | remote API (0 local) |

### coding-20/15

| Label | Tokens | Rounds | Execs | Wall (s) | Provenance | Serving RAM |
|---|---:|---:|---:|---:|---|---|
| A | 5474 | 4 | 3 | 104.5 | harness | 11.5-12.5 GB local 11.71 GB |
| B | 4343 | 2 | 1 | 84.3 | harness | 11.5-12.5 GB local 11.71 GB |
| C | 450 | 1 | 1 | 10 | self-report | remote API (0 local) |
| D | 1500 | 4 | 2 | 19 | self-report | remote API (0 local) |
| E | 9908 | 5 | 3 | 186 | harness | 11.0-11.3 GB local 10.98 GB |
| F | 450 | 1 | 2 | 360 | self-report | remote API (0 local) |
| G | 190 | 2 | 1 | 155 | self-report | remote API (0 local) |
| H | 3400 | 2 | 2 | 420 | self-report | remote API (0 local) |
| I | 6380 | 3 | 2 | 115.4 | harness | 11.0-11.3 GB local 10.98 GB |

### coding-20/19

| Label | Tokens | Rounds | Execs | Wall (s) | Provenance | Serving RAM |
|---|---:|---:|---:|---:|---|---|
| A | 4034 | 3 | 2 | 66.9 | harness | 11.0-11.3 GB local 10.98 GB |
| B | 450 | 2 | 4 | 420 | self-report | remote API (0 local) |
| C | 3892 | 5 | 3 | 81.5 | harness | 11.5-12.5 GB local 11.71 GB |
| D | 1500 | 4 | 2 | 26 | self-report | remote API (0 local) |
| E | 240 | 2 | 1 | 190 | self-report | remote API (0 local) |
| F | 450 | 1 | 1 | 10 | self-report | remote API (0 local) |
| G | 2522 | 3 | 2 | 43.6 | harness | 11.5-12.5 GB local 11.71 GB |
| H | 2400 | 1 | 2 | 300 | self-report | remote API (0 local) |
| I | 5127 | 7 | 5 | 94.2 | harness | 11.0-11.3 GB local 10.98 GB |

### testset2/01

| Label | Tokens | Rounds | Execs | Wall (s) | Provenance | Serving RAM |
|---|---:|---:|---:|---:|---|---|
| A | 2953 | 3 | 2 | 50.6 | harness | 11.0-11.3 GB local 10.98 GB |
| B | 1200 | 3 | 1 | 17 | self-report | remote API (0 local) |
| C | 2200 | 1 | 1 | 300 | self-report | remote API (0 local) |
| D | 10014 | 4 | 3 | 223.4 | harness | 11.5-12.5 GB local 11.71 GB |
| E | 600 | 1 | 1 | 12 | self-report | remote API (0 local) |
| F | 250 | 2 | 1 | 160 | self-report | remote API (0 local) |
| G | 9893 | 4 | 3 | 212.2 | harness | 11.0-11.3 GB local 10.98 GB |
| H | 5750 | 5 | 2 | 110 | harness | 11.5-12.5 GB local 11.71 GB |
| I | 500 | 2 | 4 | 420 | self-report | remote API (0 local) |

### testset2/02

| Label | Tokens | Rounds | Execs | Wall (s) | Provenance | Serving RAM |
|---|---:|---:|---:|---:|---|---|
| A | 3000 | 2 | 4 | 480 | self-report | remote API (0 local) |
| B | 330 | 2 | 2 | 240 | self-report | remote API (0 local) |
| C | 800 | 3 | 6 | 720 | self-report | remote API (0 local) |
| D | 3500 | 4 | 2 | 52 | self-report | remote API (0 local) |
| E | 15379 | 9 | 8 | 304.7 | harness | 11.5-12.5 GB local 11.71 GB |
| F | 1800 | 2 | 4 | 60 | self-report | remote API (0 local) |
| G | 14868 | 9 | 8 | 303 | harness | 11.5-12.5 GB local 11.71 GB |
| H | 19907 | 8 | 7 | 382.4 | harness | 11.0-11.3 GB local 10.98 GB |
| I | 8206 | 7 | 6 | 143.9 | harness | 11.0-11.3 GB local 10.98 GB |

### testset2/03

| Label | Tokens | Rounds | Execs | Wall (s) | Provenance | Serving RAM |
|---|---:|---:|---:|---:|---|---|
| A | 10189 | 5 | 4 | 183.6 | harness | 11.5-12.5 GB local 11.71 GB |
| B | 12092 | 8 | 7 | 223.9 | harness | 11.0-11.3 GB local 10.98 GB |
| C | 2200 | 1 | 1 | 300 | self-report | remote API (0 local) |
| D | 7037 | 7 | 6 | 127.7 | harness | 11.5-12.5 GB local 11.71 GB |
| E | 700 | 1 | 1 | 10 | self-report | remote API (0 local) |
| F | 2200 | 3 | 1 | 27 | self-report | remote API (0 local) |
| G | 8605 | 7 | 6 | 130.1 | harness | 11.0-11.3 GB local 10.98 GB |
| H | 300 | 3 | 2 | 210 | self-report | remote API (0 local) |
| I | 500 | 1 | 2 | 300 | self-report | remote API (0 local) |

### testset2/04

| Label | Tokens | Rounds | Execs | Wall (s) | Provenance | Serving RAM |
|---|---:|---:|---:|---:|---|---|
| A | 12016 | 8 | 7 | 221 | harness | 11.0-11.3 GB local 10.98 GB |
| B | 600 | 1 | 1 | 10 | self-report | remote API (0 local) |
| C | 280 | 2 | 1 | 170 | self-report | remote API (0 local) |
| D | 2500 | 4 | 2 | 29 | self-report | remote API (0 local) |
| E | 2800 | 2 | 4 | 420 | self-report | remote API (0 local) |
| F | 450 | 2 | 4 | 300 | self-report | remote API (0 local) |
| G | 5869 | 5 | 3 | 100 | harness | 11.5-12.5 GB local 11.71 GB |
| H | 7791 | 4 | 3 | 145.9 | harness | 11.5-12.5 GB local 11.71 GB |
| I | 7968 | 6 | 5 | 133.1 | harness | 11.0-11.3 GB local 10.98 GB |

### testset2/05

| Label | Tokens | Rounds | Execs | Wall (s) | Provenance | Serving RAM |
|---|---:|---:|---:|---:|---|---|
| A | 4501 | 3 | 2 | 79.1 | harness | 11.5-12.5 GB local 11.71 GB |
| B | 450 | 1 | 2 | 240 | self-report | remote API (0 local) |
| C | 4642 | 4 | 3 | 76.2 | harness | 11.0-11.3 GB local 10.98 GB |
| D | 1800 | 1 | 2 | 240 | self-report | remote API (0 local) |
| E | 5666 | 3 | 2 | 94.8 | harness | 11.0-11.3 GB local 10.98 GB |
| F | 320 | 2 | 1 | 205 | self-report | remote API (0 local) |
| G | 1600 | 3 | 1 | 20 | self-report | remote API (0 local) |
| H | 4811 | 3 | 2 | 85.3 | harness | 11.5-12.5 GB local 11.71 GB |
| I | 700 | 1 | 1 | 12 | self-report | remote API (0 local) |

### testset2/06

| Label | Tokens | Rounds | Execs | Wall (s) | Provenance | Serving RAM |
|---|---:|---:|---:|---:|---|---|
| A | 900 | 3 | 1 | 16 | self-report | remote API (0 local) |
| B | 1400 | 1 | 1 | 180 | self-report | remote API (0 local) |
| C | 450 | 1 | 1 | 10 | self-report | remote API (0 local) |
| E | 4728 | 3 | 1 | 91.3 | harness | 11.0-11.3 GB local 10.98 GB |
| F | 4912 | 3 | 2 | 90.3 | harness | 11.0-11.3 GB local 10.98 GB |
| G | 240 | 2 | 1 | 145 | self-report | remote API (0 local) |
| H | 3361 | 4 | 2 | 54.5 | harness | 11.5-12.5 GB local 11.71 GB |
| I | 400 | 2 | 3 | 240 | self-report | remote API (0 local) |

### testset2/07

| Label | Tokens | Rounds | Execs | Wall (s) | Provenance | Serving RAM |
|---|---:|---:|---:|---:|---|---|
| A | 3560 | 3 | 2 | 60.8 | harness | 11.0-11.3 GB local 10.98 GB |
| B | 4420 | 5 | 3 | 89.4 | harness | 11.0-11.3 GB local 10.98 GB |
| C | 1500 | 1 | 1 | 180 | self-report | remote API (0 local) |
| D | 600 | 2 | 2 | 15 | self-report | remote API (0 local) |
| E | 290 | 2 | 1 | 185 | self-report | remote API (0 local) |
| F | 450 | 1 | 2 | 300 | self-report | remote API (0 local) |
| G | 1000 | 3 | 1 | 28 | self-report | remote API (0 local) |
| I | 2026 | 3 | 2 | 36.5 | harness | 11.5-12.5 GB local 11.71 GB |

### testset2/08

| Label | Tokens | Rounds | Execs | Wall (s) | Provenance | Serving RAM |
|---|---:|---:|---:|---:|---|---|
| A | 1800 | 1 | 2 | 240 | self-report | remote API (0 local) |
| B | 11491 | 8 | 7 | 205.9 | harness | 11.5-12.5 GB local 11.71 GB |
| C | 12818 | 7 | 6 | 263.2 | harness | 11.0-11.3 GB local 10.98 GB |
| D | 300 | 2 | 1 | 175 | self-report | remote API (0 local) |
| F | 1200 | 3 | 1 | 20 | self-report | remote API (0 local) |
| G | 19033 | 10 | 9 | 368.4 | harness | 11.0-11.3 GB local 10.98 GB |
| H | 550 | 2 | 4 | 420 | self-report | remote API (0 local) |
| I | 500 | 1 | 1 | 10 | self-report | remote API (0 local) |

### testset2/09

| Label | Tokens | Rounds | Execs | Wall (s) | Provenance | Serving RAM |
|---|---:|---:|---:|---:|---|---|
| A | 18270 | 9 | 8 | 389.4 | harness | 11.5-12.5 GB local 11.71 GB |
| B | 1200 | 1 | 1 | 30 | self-report | remote API (0 local) |
| C | 38079 | 8 | 7 | 908.5 | harness | 11.0-11.3 GB local 10.98 GB |
| D | 11943 | 7 | 6 | 203.6 | harness | 11.0-11.3 GB local 10.98 GB |
| F | 5200 | 4 | 10 | 900 | self-report | remote API (0 local) |
| H | 1400 | 5 | 12 | 1500 | self-report | remote API (0 local) |
| I | 420 | 3 | 2 | 330 | self-report | remote API (0 local) |

### testset2/10

| Label | Tokens | Rounds | Execs | Wall (s) | Provenance | Serving RAM |
|---|---:|---:|---:|---:|---|---|
| A | 7563 | 2 | 1 | 153.1 | harness | 11.0-11.3 GB local 10.98 GB |
| B | 1100 | 1 | 1 | 15 | self-report | remote API (0 local) |
| E | 500 | 2 | 5 | 420 | self-report | remote API (0 local) |
| F | 380 | 3 | 2 | 260 | self-report | remote API (0 local) |
| G | 2200 | 2 | 5 | 300 | self-report | remote API (0 local) |
| H | 13064 | 6 | 4 | 269.4 | harness | 11.5-12.5 GB local 11.71 GB |
| I | 14325 | 9 | 8 | 304.2 | harness | 11.0-11.3 GB local 10.98 GB |

### testset2/11

| Label | Tokens | Rounds | Execs | Wall (s) | Provenance | Serving RAM |
|---|---:|---:|---:|---:|---|---|
| A | 9601 | 7 | 6 | 162.1 | harness | 11.0-11.3 GB local 10.98 GB |
| B | 1000 | 1 | 1 | 20 | self-report | remote API (0 local) |
| C | 6000 | 5 | 12 | 1500 | self-report | remote API (0 local) |
| E | 15982 | 6 | 4 | 260.2 | harness | 11.0-11.3 GB local 10.98 GB |
| F | 450 | 1 | 2 | 360 | self-report | remote API (0 local) |
| G | 3352 | 4 | 3 | 55 | harness | 11.5-12.5 GB local 11.71 GB |
| H | 400 | 2 | 1 | 295 | self-report | remote API (0 local) |

### testset2/12

| Label | Tokens | Rounds | Execs | Wall (s) | Provenance | Serving RAM |
|---|---:|---:|---:|---:|---|---|
| A | 280 | 2 | 1 | 185 | self-report | remote API (0 local) |
| B | 8567 | 6 | 5 | 153.2 | harness | 11.0-11.3 GB local 10.98 GB |
| C | 3175 | 3 | 2 | 59.9 | harness | 11.5-12.5 GB local 11.71 GB |
| E | 600 | 1 | 1 | 10 | self-report | remote API (0 local) |
| F | 3903 | 3 | 2 | 64.5 | harness | 11.0-11.3 GB local 10.98 GB |
| G | 450 | 2 | 3 | 300 | self-report | remote API (0 local) |
| I | 1800 | 2 | 4 | 420 | self-report | remote API (0 local) |

### testset2/13

| Label | Tokens | Rounds | Execs | Wall (s) | Provenance | Serving RAM |
|---|---:|---:|---:|---:|---|---|
| A | 260 | 2 | 1 | 165 | self-report | remote API (0 local) |
| C | 6035 | 6 | 5 | 106.3 | harness | 11.5-12.5 GB local 11.71 GB |
| D | 1500 | 2 | 3 | 300 | self-report | remote API (0 local) |
| E | 600 | 1 | 1 | 10 | self-report | remote API (0 local) |
| F | 450 | 1 | 2 | 300 | self-report | remote API (0 local) |
| H | 12905 | 6 | 5 | 256.9 | harness | 11.0-11.3 GB local 10.98 GB |
| I | 4465 | 4 | 2 | 69.3 | harness | 11.0-11.3 GB local 10.98 GB |

### testset2/14

| Label | Tokens | Rounds | Execs | Wall (s) | Provenance | Serving RAM |
|---|---:|---:|---:|---:|---|---|
| A | 5144 | 3 | 1 | 104.3 | harness | 11.5-12.5 GB local 11.71 GB |
| B | 10855 | 9 | 8 | 198.7 | harness | 11.0-11.3 GB local 10.98 GB |
| D | 8212 | 6 | 5 | 158.9 | harness | 11.0-11.3 GB local 10.98 GB |
| E | 1600 | 2 | 3 | 300 | self-report | remote API (0 local) |
| G | 260 | 2 | 1 | 175 | self-report | remote API (0 local) |
| H | 900 | 2 | 2 | 30 | self-report | remote API (0 local) |
| I | 500 | 3 | 7 | 480 | self-report | remote API (0 local) |

### testset2/15

| Label | Tokens | Rounds | Execs | Wall (s) | Provenance | Serving RAM |
|---|---:|---:|---:|---:|---|---|
| A | 3778 | 3 | 2 | 68.9 | harness | 11.5-12.5 GB local 11.71 GB |
| B | 7118 | 3 | 2 | 119.1 | harness | 11.0-11.3 GB local 10.98 GB |
| C | 500 | 1 | 1 | 10 | self-report | remote API (0 local) |
| D | 400 | 1 | 2 | 240 | self-report | remote API (0 local) |
| E | 2000 | 3 | 5 | 600 | self-report | remote API (0 local) |
| F | 3746 | 3 | 2 | 59.3 | harness | 11.0-11.3 GB local 10.98 GB |
| G | 290 | 2 | 1 | 190 | self-report | remote API (0 local) |

## Final league table

Scores: 3 = top/tied-best, 2 = upper-middle, 1 = lower-middle, 0 = clear failure. `Σscore` and mistake counts aggregate over all questions where a label is present (n varies by label); `avg = Σscore/n`. Label slots are independently permuted across questions, so these per-label aggregates are mechanical summary rows, not author/model identities. Serving RAM is counts of `remote API (0 local)` / `10.98 GB local` / `11.71 GB local`; RAM classes partially narrow source identity but no identity is inferred or speculated. `H/S` = harness-recorded / self-reported timing provenance. Totals across all 172 submissions: 718,653 tokens, 34,200.4 s wall, 585 rounds, 525 execs.

| Label | n | Σscore | avg | none | spec | interface | num/stab | resource | robustness | style | Tokens | Wall (s) | H/S | RAM R/10.98/11.71 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| C | 19 | 54 | 2.84 | 18 | 0 | 0 | 0 | 1 | 0 | 0 | 104621 | 5282.0 | 9/10 | 10/6/3 |
| B | 20 | 54 | 2.70 | 17 | 1 | 0 | 2 | 0 | 0 | 0 | 70204 | 3363.7 | 8/12 | 12/6/2 |
| F | 20 | 54 | 2.70 | 16 | 0 | 0 | 0 | 1 | 1 | 2 | 43777 | 4552.6 | 4/16 | 16/3/1 |
| E | 19 | 51 | 2.68 | 17 | 0 | 0 | 2 | 0 | 0 | 0 | 88992 | 3699.5 | 7/12 | 12/5/2 |
| H | 18 | 48 | 2.67 | 15 | 1 | 0 | 1 | 0 | 1 | 0 | 97427 | 5403.1 | 9/9 | 9/2/7 |
| D | 17 | 44 | 2.59 | 15 | 0 | 1 | 1 | 0 | 0 | 0 | 78810 | 2421.3 | 8/9 | 9/4/4 |
| A | 21 | 53 | 2.52 | 16 | 0 | 1 | 2 | 1 | 0 | 1 | 95523 | 3115.3 | 12/9 | 9/6/6 |
| I | 19 | 47 | 2.47 | 16 | 1 | 0 | 2 | 0 | 0 | 0 | 61790 | 3429.3 | 8/11 | 11/6/2 |
| G | 19 | 45 | 2.37 | 15 | 1 | 1 | 0 | 1 | 1 | 0 | 77509 | 2933.6 | 9/10 | 10/4/5 |

Mistake-class totals over all 172 submissions: numerical/stability 10, spec-reading 4, resource 4, interface 3, robustness 3, style-only 3, none 145.

## Verdict

**Does more effort (tokens/rounds) correlate with better code?** No positive association is visible in these bundles; the pooled association is negative. Across 172 submissions, Spearman correlations with blind score are -0.30 for tokens and -0.27 for rounds (Pearson tokens -0.40, rounds -0.31); score-3 submissions average 3,269 tokens/3.05 rounds versus 12,506 tokens/5.50 rounds for score-0 submissions. High-effort failures are common (e.g., coding-20/01 D 7,390 tokens and H 8,656 tokens, testset2/03 A 10,189/G 8,605, testset2/09 C 38,079). This is not a causal estimate: provenance is heavily confounded with effort reporting. The 98 remote-API submissions are all self-reported, with rounded/imputed-looking meta (mean score 2.82, mean 1,114 tokens), whereas the 74 local/harness-recorded submissions have unrounded measured telemetry (mean score 2.35, mean 8,236 tokens). Self-reported tokens/wall may be fabricated or rounded, so the negative correlation cannot establish that extra effort causes worse code; it does show that extra recorded effort did not buy better code here.

**Quality-per-GB and remote zero-local-RAM advantage.** Remote-API submissions use zero local serving RAM and have the highest mean score (2.82) and the highest share of scores >=2 (95%, 93/98). Local 10.98 GB submissions average 2.24 and 79% >=2 (33/42); local 11.71 GB submissions average 2.50 and 91% >=2 (29/32). Thus local quality is about 0.20-0.21 score points per GB, whereas the remote class has no finite local-RAM denominator and dominates on both blind code quality and local memory. The advantage is not free: remote execution depends on an external API (network availability, provider rate limits/quota, latency, cost, and data transfer), none of which is priced in this blind code read; it also cannot run fully offline.

**Is any RAM cost justified?** On the evidence in these bundles, no RAM cost is justified by code quality: both local RAM tiers score below the zero-local-RAM remote class, and the 11.71 GB tier's +0.26 mean-score edge over 10.98 GB is small, based on a different mix of questions/labels, and still below remote. The local classes do not compensate with a measured quality-per-GB advantage. A local model could still be justified by unmeasured requirements such as offline operation, privacy, or API independence, but this assessment provides no code-quality case for paying 10.98-11.71 GB of local serving RAM.

As of 2026-12-14 (UTC).

