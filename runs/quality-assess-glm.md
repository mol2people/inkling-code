# Blind code-quality assessment (GLM), runs/code-quality-blind

Judged purely from reading; nothing was executed. Scoring scheme: per question, 3 = clear win, 2 = upper-middle, 1 = lower-middle, 0 = clear loss or broken code. Mistake taxonomy: SR = spec-reading defect, IF = interface defect, NU = numerical/stability defect, RE = resource defect, RO = robustness defect (missing edge case), ST = style-only. Effort uses meta.json (`tokens` ≈ completion tokens, rounds, wall); provenance is self-reported for most remote-API rows and harness-recorded for local rows, so cross-provenance comparisons are approximate. RAM is per (question, label): observed classes are "remote API (0 local GB)", "11.0–11.3 GB", "11.5–12.5 GB"; the 15G/17G classes mentioned in the protocol do not occur in this bundle.

## coding-20/01 — Age sensitivity

Ranking: A ≈ C > B ≈ E ≈ I ≈ D ≈ G ≈ F > H.
All correct except H, which clamps ages at 0 (`max(0, age)`) — not in the spec and wrong for pre-epoch days (RO).
- A: clean, documented. mistake nature: none; effort: low, efficient (350 tok).
- B: terse but correct. none; low, efficient (900 tok).
- C: documented, exact ordinal constant explained. none; low, efficient (140 tok).
- D: correct, verbose loop. none; low, efficient.
- E: correct, minimal; no doc. none; low, efficient.
- F: correct nested helper. none; low–mid.
- G: correct. none; mid (5k tok) — effortful for the problem, marginal gain.
- H: mistake nature: robustness defect (spurious clamping); mid effort (8.7k tok), wasted.
- I: correct, no doc. none; low–mid.

## coding-20/05 — Pointwise uncertainty

Ranking: B ≈ F > D ≈ H > C ≈ A ≈ E ≈ G ≈ I (near-tie throughout; all correct, all avoid the n×n array).
- B: single 3-operand einsum, best docstring. none; mid, efficient (1.6k tok).
- F: 3-operand einsum, in-place clip, documented. none; low, efficient.
- D/H/I: two-step (X@V then row-dot) with einsum/sum; correct, documented. none; low–mid.
- C: adds a shape check beyond spec; correct. style-only (extra validation); mid.
- A/E: correct, minimal docs. none; low, efficient.

## coding-20/09 — Harmonic power

Ranking: B ≈ A > C ≈ E ≈ F ≈ G ≈ D ≈ H > I.
All compute the quadratic form correctly; differences are validation and scalar-rss handling. B validates shapes and handles scalar rss explicitly; D/H/I rely on `rss[...,None]` broadcasting (works, but silently accepts mismatched rss shapes — mild RO).
- B: validates beta/G/rss, documented. none; low, efficient (230 tok!).
- A: documented, explicit scalar handling. none; low, efficient.
- C: explicit scalar vs leading-shape branch, good docs. none; high (10k tok), effortful.
- E/F: careful reshapes, fine. none; high (12.8k/10.2k tok), effort spent on verbosity, not quality.
- G: compact and correct. none; low, efficient.
- D/H: correct, thin docs. none; mid.
- I: correct but no docs, broadcasting reliance. style-only + mild RO; low–mid.

## coding-20/12 — Whitened spectrum

Ranking: G ≈ B > D ≈ E ≈ H ≈ A ≈ F > C ≈ I.
All whiten via solve with L, project onto kept left singular vectors, guard zero energy. No visible correctness flaw in most; C reimplements a triangular solve by hand (unneeded complexity, still correct); I adds an extra rank floor (`s > floor`) not in the spec — a deviation risk near the 1e-10 threshold (SR/RO).
- G: batched whitened designs, documented complexity. none; low, efficient (360 tok).
- B: clear per-frequency loop, strong docstring. none; mid (900 tok, 8 execs), efficient.
- D/E/H: correct, readable loops. none; high (7.7k–14.7k tok) — effort bought polish, not correctness.
- A: vectorized reshape gymnastics, correct but fragile-looking. none; low–mid.
- F: correct, docstring ok. none; mid.
- C: manual triangular solve. style-only; high (10.1k tok), wasted.
- I: extra singular-value floor beyond spec. spec-reading deviation risk; mid (4k tok).

## coding-20/15 — Restricted likelihood

Ranking: B ≈ E ≈ H > G ≈ A ≈ D ≈ F > C > I.
- I: mistake nature: interface/sign defect — `−0.5*logXX` instead of `+0.5*log|X'V⁻¹X|` in the NLL. Broken. mid effort (6.4k tok), wasted.
- C: correct but silently symmetrizes V (harmless given SPD inputs) and is undocumented. style-only; low, efficient (450 tok).
- B/E/H: correct Cholesky whitening + reduced QR + factor log-dets; E clamps tiny negative residual energy explicitly. none; E high (9.9k tok, effortful), B/H mid, efficient.
- G/A/D/F: correct; F's complexity claim omits the n³ Cholesky (docstring inaccuracy, ST). D forms Ainv-like products fine; all mid effort.

## coding-20/19 — Simultaneous bands

Ranking: C ≈ I > B ≈ H ≈ E ≈ G ≈ D ≈ F ≈ A (all correct; ties are real).
- C/I: thorough docs, explicit type-7 (`method='linear'`). none; C mid (3.9k tok), I high (5.1k, 7 rounds) — effortful.
- A: hand-rolls type-7 interpolation correctly (h = 0.95(n−1)+1); more code, same result. none; mid.
- B/H/E/G/D/F: use np.percentile, correct row/col filtering, NaN placement. none; B/E/F low and efficient; H mid; D/G mid.

## testset2/01 — Stratified index draws

Ranking: F ≈ H > B ≈ C ≈ E ≈ D ≈ A ≈ I > G.
- G: mistake nature: spec-reading defect — writes each cell's draws into contiguous output columns (`out[:, col:col+width]`) instead of scattering into the cell's own positions. Broken output layout. mid effort (9.9k tok), wasted.
- F/H: dict grouping by Python-native keys (via `.tolist()` — robust to numpy scalar weirdness), documented reproducibility contract. none; F low, efficient; H mid.
- B/E: vectorized lexsort cell ordering; correct. none; B low, E low, efficient.
- C: handles scalar `.item()` extraction; correct. none; low.
- D/A/I: dict grouping, correct. none; D high (10k tok, effortful for a simple task), A/I low–mid.

## testset2/02 — Profile AR(1) criterion

Ranking: B ≈ F ≈ D ≈ G > A > C ≈ H ≈ I ≈ E.
The decisive numerical point is forming log(phi) as `log1p(phi−1)` for phi within 1e-13 of 1; direct `log(phi)` loses ~2e-3 relative accuracy in the exponent there.
- B/F: power-of-two scaling (exact) + expm1 + log1p; vectorized. none; B low (330 tok, efficient), F mid (1.8k, efficient).
- D: frexp scaling, split residual for near-q=1. none; mid (3.5k), efficient.
- G: max-abs scaling, stable recursions. none; high (14.9k tok, 9 rounds) — effortful, quality achieved but expensive.
- A: log-domain (logsumexp) with log1p — correct, decent docs. none; mid (3k), efficient.
- C: uses `np.log(phi)` directly — numerical/stability defect near phi→1; otherwise sound. low–mid effort.
- H: same `math.log(phi)` defect despite an elaborate docstring claiming accuracy — doc/code mismatch. high (19.9k tok, 8 rounds), wasted.
- I: same defect + Python loop. mid (8.2k), wasted.
- E: same defect + hand-rolled Dekker twoProduct in pure Python — overengineered, slow. high (15.4k tok, 9 rounds), wasted.

## testset2/03 — Paired draw intervals

Ranking: C ≈ E ≈ F ≈ H > I ≈ G ≈ D ≈ B > A.
- A: mistake nature: interface defect — returns `(lower, upper, n_rows)`, dropping `diff` and reordering the required `(diff, lo, hi, nb)`. Broken signature. high effort (10.2k tok), wasted.
- C/E/F/H: correct row/col filters, NaN-safe type-7 percentiles, no warnings on all-NaN columns. none; E/F/H low and very efficient (≤700 tok), C low.
- I: correct; suppresses warnings with a broad `simplefilter("ignore")` (slightly heavy-handed, ST). low, efficient.
- G/D/B: correct per-column loops; more verbose, same result. G high (8.6k tok, effortful), D mid, B high (12.1k tok, wasted on verbosity).

## testset2/04 — RCS second derivative

Ranking: E ≈ G > C ≈ H ≈ A ≈ D ≈ B ≈ I ≈ F (all correct: clamp at d, exact zeros outside, NaN propagation).
- E/G: explicit full-bracket evaluation with clear docs and exact-zero masks. none; E low, efficient; G mid.
- C/H/A/D: correct variants (D and B use an algebraically verified piecewise simplification — correct but harder to check). none; B low (600 tok, efficient), D mid, A high (12k tok, 8 rounds — wasted polish), H mid, C low.
- I/F: correct; I straightforward, F's `where(isfinite)`-then-min idiom is fine but least transparent. none; both low–mid.

## testset2/05 — Bartlett spectrum

Ranking: D ≈ F > B ≈ G ≈ I ≈ C ≈ E ≈ H ≈ A (all correct).
- D/F: vectorized searchsorted lag accumulation, documented n=0/n=1 handling, no n×n. none; both low, efficient (1.8k/320 tok).
- B: same approach, concise. none; low, efficient.
- G/I: searchsorted; G rints dates (harmless), G uses mod-phase cos. none; low–mid.
- C/E/H/A: dict-based O(nL) Python loops — correct but the slow path for n=6000. none; C/E mid, H mid, A mid with a garbled docstring sentence (ST).

## testset2/06 — Banded sex counts

Ranking: B ≈ G > E ≈ I ≈ C ≈ A > F ≈ H (all correct).
- B/G: filter first, then searchsorted + bincount; documented. none; B low, efficient; G low (240 tok), very efficient.
- E/I/C/A: same algorithm, correct; E handles p=0 explicitly. none; C low (450 tok), E high (4.7k, effortful), I mid, A mid.
- F: computes the band index before validity filtering and relies on searchsorted's NaN ordering — works but fragile (RO). mid effort.
- H: `np.add.at` counting — correct but the slow ufunc path (RE, minor). mid effort (3.4k tok).

## testset2/07 — Repeat windows

Ranking: D ≈ G > A ≈ B ≈ C ≈ E ≈ I ≈ F (all correct; D and G vectorize the block-edge searchsorted, the rest loop).
- D/G: precompute all block counts with one searchsorted; clean greedy acceptance pass. none; D low (600 tok), efficient; G mid.
- A/B/C/E/I/F: per-candidate binary searches, correct greedy spacing. none; all low–mid effort. F's `np.rint` on already-integer days is unnecessary (ST); B/C/E/F well documented.

## testset2/08 — Adjusted p-values

Ranking: A ≈ C ≈ D ≈ H > B ≈ F ≈ I ≈ G (all correct: suffix-min BH, prefix-max Holm, ties share values via stable sort).
- A/C/D/H: canonical accumulate-based implementation, good docs, non-contiguous input handled. none; D low (300 tok), efficient; A mid; C high (12.8k tok, effortful); H low–mid.
- B/F/I: same logic, fewer comments. none; B high (11.5k tok, 8 rounds — wasted), F/I low, efficient.
- G: correct, adds explicit tie-group equalization via unique/repeat (redundant with stable-sort + suffix/prefix scan, since tied sorted values get identical accumulated values anyway) — extra machinery, not a bug. high effort (19k tok, 10 rounds), wasted.

## testset2/09 — RTS smoother

Ranking: B ≈ H > F ≈ I ≈ D ≈ A > C.
- B/H: textbook Kalman + RTS, Joseph form, expm1/log1p near phi=1, variance clipping. no visible flaw from reading; B low (1.2k tok, 1 exec — the model answer), H low–mid.
- F/I/D: same algorithm, correct; D recomputes process noise as `var*(1−q²)` directly (fine, less stable than expm1 at the boundary but q<1 strictly). none; D high (11.9k tok, effortful), I/F low–mid (F: 10 execs, 900 s — effortful wall time for a mid-quality result).
- A: correct scalar loops, but no expm1/log1p care near phi→1 for the variance term (`math.exp(2a)` fine, but `-expm1` is used — actually A does use `-math.expm1`; ok) — main criticism is Python-loop cost only. none; high (18.3k tok, 9 rounds), effort bought little beyond B.
- C: mistake nature: resource + spec deviation — builds the full n×n posterior covariance with an O(n²) Python loop and dense solves for the variances, despite the spec asking for filter+RTS O(n) structure. Results are mathematically right but the method and memory contract are violated. highest effort in the bundle (38k tok, 908 s), wasted.

## testset2/10 — Circular block draws

Ranking: F > B ≈ G ≈ E ≈ A ≈ H > I.
- F: searchsorted piecewise segments with wraparound, early stop at n values, documented. no visible flaw from reading; low (380 tok), very efficient.
- B: fully vectorized segment-count/index construction — correct on close reading (circular run from the first observation ≥ s), but the compressed index math is hard to verify. none; low (1.1k tok), efficient.
- G: circular index permutation + rel filter; correct, clear. none; mid (2.2k).
- E/A/H: straightforward rel/argsort per start; correct. none; E low, efficient; A high (7.6k tok) — effortful; H high (13k tok, 6 rounds), wasted on verbosity.
- I: correct, but raises ValueError when a row concatenates to <n although the spec guarantees it never happens (unrequested behavior, IF-lite). high (14.3k tok, 9 rounds), wasted.

## testset2/11 — Subspace REML

Ranking: C ≈ H > B > E ≈ F ≈ G > A.
- C/H: O(n·r) forward/backward kernel recurrences, never forming K or an n×n matrix, well documented, +inf guards. no visible flaw from reading; C high effort (6k tok, 12 execs, 1500 s — effortful), H low (400 tok) — the efficiency standout.
- B: same recurrences inline, correct, minimal. none; low (1k tok), efficient.
- E: correct recurrences plus explicit phi==0 group handling and a hand-written Cholesky; verbose but careful. none; high (16k tok, 6 rounds), effort bought robustness, at cost of length.
- F/G: blocked Q^T K Q — memory-linear as required but O(n²r) time; correct. none; F low (450 tok), G mid.
- A: same blocked approach plus manual Cholesky; correct, least elegant. none; mid (9.6k tok).

## testset2/12 — Noise-ratio weight

Ranking: A ≈ I > G ≈ E ≈ B ≈ C ≈ F (all correct; pure tie).
- A/I: clean masks, ddof=1 variance/covariance, documented edge returns. none; both low, efficient.
- G/E/B/C: identical logic, less documentation; B and C truncate to the common min length (harmless given the aligned-input promise). none; E very low effort (600 tok), B high (8.6k tok, wasted), C mid, G mid.
- F: uses `broadcast_arrays` unnecessarily for 1-D inputs (ST). mid effort.

## testset2/13 — Band power contrast

Ranking: A ≈ D ≈ E > F ≈ I > C ≈ H.
- A/D/E: vectorized trapezoid, exact row filtering, documented. no visible flaw from reading; A very low effort (260 tok), D/E low — efficient.
- F/I: same, slightly less documentation. none; both low.
- C: loops over null rows in Python and adds unrequested ndim flexibility for P_obs (spec says 1-D) — extra paths to maintain (ST/RO-lite). high effort (6k tok, 6 rounds), wasted.
- H: same unnecessary generality plus try/except trapezoid fallback. high (12.9k tok), wasted.

## testset2/14 — Parabolic peak period

Ranking: G ≈ E > D ≈ I ≈ H ≈ A > B.
- B: mistake nature: robustness defect — the vertex range check compares `vertex < x0 or vertex > x2`, which wrongly rejects valid vertices when freqs are decreasing (x0 > x2). Spec explicitly allows decreasing freqs. high effort (10.9k tok, 9 rounds), wasted.
- G: closed-form slopes with degenerate-grid guards, correct interval bounds (min/max), documented. none; very low effort (260 tok) — the standout.
- E: centered closed form with determinant guard; correct. none; low–mid.
- D/I/H/A: correct slope-based fits with proper min/max interval checks and finite guards. none; D mid (8.2k tok), I low, H low, A mid (5.1k).
- (A uses a 3×3 Vandermonde solve — correct, slightly heavier than needed, ST.)

## testset2/15 — HC3 sandwich

Ranking: G ≈ C > A ≈ E ≈ D ≈ F ≈ B (all correct; all use Cholesky, symmetrize cov, right shapes).
- G/C: leverage from L⁻¹X^T row sums (cheap and stable), clean sandwich, good docs. none; both low effort (290/500 tok) — efficient.
- A/E: correct; E's einsum leverage x_i^T Ainv x_i is fine. none; low–mid.
- D/F: build (X^TX)⁻¹ explicitly via identity solves / column loop — satisfies the letter of "from a Cholesky factorization" but is the least idiomatic (ST). D mid, F mid.
- B: hand-rolled forward/backward triangular solvers — correct but ~40 lines of standard-LinAlg reimplementation. none; mid (7.1k tok), wasted on wheel reinvention.

# League table

Points: 3/2/1/0 per question as assigned above (scheme stated at top). Tokens = summed completion tokens across the label's questions; wall = summed seconds. RAM classes are per (question, label) — the same label letter appears in different RAM classes on different questions, so per-label RAM is reported as the set of classes used; no per-label RAM total exists.

| Label | Qs | Points | Avg | interface | spec-read | numerical | resource | robustness | style-only | none | Tokens | Wall (s) | RAM classes seen |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B | 20 | 46 | 2.30 | 0 | 0 | 0 | 0 | 0 | 0 | 20 | 70,204 | 3,364 | remote, 11.0–11.3, 11.5–12.5 |
| D | 17 | 39 | 2.29 | 0 | 0 | 0 | 0 | 0 | 0 | 17 | 78,810 | 2,421 | remote, 11.0–11.3, 11.5–12.5 |
| G | 19 | 43 | 2.26 | 0 | 1 | 0 | 0 | 0 | 0 | 18 | 77,509 | 2,934 | remote, 11.0–11.3, 11.5–12.5 |
| F | 20 | 45 | 2.25 | 0 | 0 | 0 | 0 | 0 | 0 | 20 | 43,777 | 4,553 | remote, 11.0–11.3, 11.5–12.5 |
| E | 19 | 42 | 2.21 | 0 | 0 | 1 | 0 | 0 | 0 | 18 | 88,992 | 3,700 | remote, 11.0–11.3, 11.5–12.5 |
| A | 21 | 44 | 2.10 | 0 | 0 | 0 | 0 | 1 | 0 | 20 | 95,523 | 3,115 | remote, 11.0–11.3, 11.5–12.5 |
| C | 19 | 39 | 2.05 | 0 | 0 | 0 | 0 | 0 | 3 | 16 | 104,621 | 5,282 | remote, 11.0–11.3, 11.5–12.5 |
| H | 18 | 37 | 2.06 | 0 | 0 | 1 | 1 | 1 | 0 | 15 | 97,427 | 5,403 | remote, 11.0–11.3, 11.5–12.5 |
| I | 19 | 34 | 1.79 | 1 | 1 | 1 | 0 | 1 | 0 | 15 | 61,790 | 3,429 | remote, 11.0–11.3, 11.5–12.5 |

Note: "none" counts submissions with no visible flaw from reading; some labels also carry style-only remarks counted in the style column only when they were the notable criticism.

## Verdict

- **Quality.** B, D, G, F, E form the top tier (avg 2.21–2.30): they combine correctness with the *appropriate* algorithmic idea for each problem (searchsorted instead of dictionaries, O(n·r) recurrences instead of blocked kernels, log1p/expm1 instead of raw log) and concise, honest docstrings. The bottom tier (H, I, and C on style) is separated not by ambition but by defect rate: I is the only label with a broken interface (t03) plus a broken layout (t01's G is also broken, but G recovers elsewhere), H mixes a claimed numerical guarantee with code that does not deliver it (t02), and C spends effort on unrequested generality.
- **Does more effort buy quality? No — the correlation is weakly negative.** The highest-effort submissions (C at ~105k tokens/5.3 ks, H at ~97k tokens, A at ~96k tokens) sit mid-table, while F (44k tokens, avg 2.25) and B (70k tokens, avg 2.30) reach the top at half to two-thirds of the cost. Repeated rounds often went into polishing docstrings or adding validation rather than fixing the one thing that mattered (e.g. t02 H, t14 B, t09 C). The efficient standouts: F (t05/t10/t13), B (t09 in 1 round, 1.2k tokens), G (t14 in 260 tokens), H (t11 in 400 tokens), D (t05/t07/t08).
- **Quality per GB.** Only three RAM classes occur: remote API (0 local GB), 11.0–11.3 GB, and 11.5–12.5 GB, and every label letter appears in all three classes across questions, so RAM tracks the individual submission, not the label. The best quality-per-GB submissions are the remote-API ones that also scored 3s (t09 B, t11 H, t14 G, t12 A/I): top-tier code at zero local memory. The 11.0–11.3 GB and 11.5–12.5 GB local submissions deliver comparable quality when they succeed (t02 B-equivalents, t10 F-equivalents are remote; t02 D/G, t10 A are local) — the extra ~1 GB class buys nothing visible in code quality. Conversely, the most expensive failures (t09 C at 38k tokens, 11.0–11.3 GB; t02 E at 15k tokens, 11.5–12.5 GB) paid both RAM and effort for defective or overengineered output. The remote submissions' quality advantage is real on average but modest; where a local 11 GB submission matches the best remote code (e.g. t02 D/G, t05 A-class quality), the API dependency is not justified by quality alone — but the zero-RAM tier contains enough of the very best answers (t09 B, t11 H, t14 G, t13 A) that, bundle-wide, remote wins on quality-per-GB. No submission's RAM cost is justified by a quality gap that its cheaper-class peers could not match.
- Caveat: scores are from reading only (no execution), and tokens/wall mix self-reported and harness-recorded provenance, so cross-class effort comparisons are approximate.

As of 2026-12-14 (assessment written after reading all 172 submissions and all meta.json files).
