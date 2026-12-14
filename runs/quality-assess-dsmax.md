# Blind quality assessment (quality-assess-dsmax)

Scope: 172 anonymous Python submissions across 21 questions in the blind bundle: coding-20 ids 01, 05, 09, 12, 15, 19 (54 submissions) and testset2 ids 01-15 (118 submissions). All submissions were read, none executed. Authoritative prompts were `benchmarks/coding-20/prompts.jsonl` and `benchmarks/testset2/python/prompts.jsonl`. No private, grading, key, or other `runs/` file was read.

## Scoring scheme and conventions

- Per-submission quality score `Q = C + E + K`, range 0-100. Higher is better; scores are judgment summaries, not ground truth.
- `C` (0-70), likely correctness: 70 = likely correct; 55 = correct core with a minor numerical/edge-risk defect; 40 = core contract/specification defect; 20 = major defect; 0 = likely wrong (none assigned).
- `E` (0-15), efficiency/process category: efficient = 15, effortful = 8, wasted = 0. Effort level is read from `meta.json`: low if rounds <= 2, tokens <= 3000, execs <= 3 and wall <= 150 s; high if rounds >= 6 or tokens >= 10000 or execs >= 7 or (wall >= 300 s and rounds >= 2); otherwise mid. Efficiency category can be efficient at high effort when the algorithm/process is proportionate, and is separate from the 15-point component.
- `K` (0-15), clarity: strong = 15, adequate = 10, weak = 5.
- Mistakes are counted separately and use one normalized nature per defective submission: interface/contract, specification/implementation, implementation/logic/type, mathematical/algebraic, numerical stability, edge case, algorithmic/performance. `mistake nature: none` means no counted defect.
- Counted mistake taxonomy across 172 entries (26 total): numerical stability 9, specification/implementation 5, algorithmic/performance 4, interface/contract 3, implementation/logic/type 2, edge case 2, mathematical/algebraic 1.

## Question assessments

### coding-20/01

Ranking (score): A = C = F (100) > B = E = G = I (95) > D (58) > H (33)

- **A** - 100/100: Returns the required tuple and preserves negative ages; clear docstring and straightforward code.
mistake nature: none; effort: low, efficient
- **B** - 95/100: Returns the required tuple with correct ages; terse but readable.
mistake nature: none; effort: mid, efficient
- **C** - 100/100: Returns the correct tuple with clear documented logic.
mistake nature: none; effort: low, efficient
- **D** - 58/100: Logic is otherwise plausible but returns a list, breaking tuple-unpacking callers; 5 rounds and 4 execs for an interface slip.
mistake nature: interface/contract: returns list instead of tuple; effort: mid, effortful
- **E** - 95/100: Short correct tuple implementation; terse but clear.
mistake nature: none; effort: low, efficient
- **F** - 100/100: Correct tuple via a helper; documented and readable.
mistake nature: none; effort: mid, efficient
- **G** - 95/100: Correct tuple; terse helper structure.
mistake nature: none; effort: mid, efficient
- **H** - 33/100: Returns a list rather than a tuple and applies max(0, age), silently changing negative ages; terse.
mistake nature: implementation/logic: returns list and clamps negative ages; effort: mid, effortful
- **I** - 95/100: Correct tuple handling; compact and readable.
mistake nature: none; effort: mid, efficient

### coding-20/05

Ranking (score): B = C = D = F = H = I (100) > A = E = G (95)

- **A** - 95/100: Correct O(np^2) sandwich avoiding dense n x n matrices; terse but clear.
mistake nature: none; effort: low, efficient
- **B** - 100/100: Correct sandwich estimator; documented and avoids n x n allocation.
mistake nature: none; effort: mid, efficient
- **C** - 100/100: Correct sandwich estimator with clear documentation.
mistake nature: none; effort: mid, efficient
- **D** - 100/100: Correct double-based sandwich; documented.
mistake nature: none; effort: low, efficient
- **E** - 95/100: Correct concise sandwich implementation; terse.
mistake nature: none; effort: mid, efficient
- **F** - 100/100: Correct sandwich estimator with documentation and clipping.
mistake nature: none; effort: low, efficient
- **G** - 95/100: Correct concise implementation; terse.
mistake nature: none; effort: mid, efficient
- **H** - 100/100: Correct sandwich estimator with clear documentation.
mistake nature: none; effort: low, efficient
- **I** - 100/100: Correct sandwich estimator with documentation.
mistake nature: none; effort: mid, efficient

### coding-20/09

Ranking (score): A = B = H (100) > D = G = I (95) > C = E = F (88)

- **A** - 100/100: Correct scalar/leading-rss handling with broadcast G; documented.
mistake nature: none; effort: mid, efficient
- **B** - 100/100: Correct vectorized G broadcast and scalar/leading-rss handling; documented.
mistake nature: none; effort: mid, efficient
- **C** - 88/100: Correct and validates non-batched input; 7 local rounds and 5 execs for a compact problem.
mistake nature: none; effort: high, effortful
- **D** - 95/100: Correct; uses symmetric G01 form consistent with the symmetric spec; terse.
mistake nature: none; effort: mid, efficient
- **E** - 88/100: Correct; 8 rounds, 7 execs and 12.8k tokens are heavy for this task.
mistake nature: none; effort: high, effortful
- **F** - 88/100: Correct; 7 rounds and 6 execs; terse.
mistake nature: none; effort: high, effortful
- **G** - 95/100: Correct symmetric-G implementation; very short.
mistake nature: none; effort: low, efficient
- **H** - 100/100: Correct vectorized G handling with documentation; self-reported long wall but low tokens.
mistake nature: none; effort: high, efficient
- **I** - 95/100: Correct scalar/vector path; terse.
mistake nature: none; effort: mid, efficient

### coding-20/12

Ranking (score): G = I (100) > A (95) > C = D = E = H (88) > B (85) > F (78)

- **A** - 95/100: Correct whitening, SVD threshold, rank handling and clipping; clear unvectorized code.
mistake nature: none; effort: low, efficient
- **B** - 85/100: Correct spectrum implementation, but self-reported 900 s and 8 execs for a simple SVD is disproportionate.
mistake nature: none; effort: high, wasted
- **C** - 88/100: Correct; 9 rounds, 8 execs and 10k tokens for a compact task.
mistake nature: none; effort: high, effortful
- **D** - 88/100: Correct; 7 rounds, 6 execs and 14.7k tokens.
mistake nature: none; effort: high, effortful
- **E** - 88/100: Correct; 7 rounds, 6 execs and 13.5k tokens.
mistake nature: none; effort: high, effortful
- **F** - 78/100: Crashes at rank zero due to unguarded sv[0] and uses full SVD; otherwise plausible.
mistake nature: edge case: unguarded sv[0] when rank is zero; full SVD; effort: high, effortful
- **G** - 100/100: Correct; concise documented implementation.
mistake nature: none; effort: mid, efficient
- **H** - 88/100: Correct with clipping; 7 rounds, 5 execs and 7.7k tokens.
mistake nature: none; effort: high, effortful
- **I** - 100/100: Vectorized whitening/SVD with rank-zero handling and clipping; extra absolute SVD floor is an extreme-ratio caveat, and rank-zero robustness is strongest.
mistake nature: none; effort: high, efficient

### coding-20/15

Ranking (score): A = G (100) > C = D = F (95) > H (93) > B (85) > E (78) > I (25)

- **A** - 100/100: Correct Cholesky/QR with stable residual and documented complexity.
mistake nature: none; effort: mid, efficient
- **B** - 85/100: Algebra correct but residual is computed by subtracting large squared norms, risking cancellation; otherwise efficient and documented.
mistake nature: numerical stability: residual formed by cancellation yw^Tyw - norm(Q^T yw)^2; effort: mid, efficient
- **C** - 95/100: Correct short stable residual computation.
mistake nature: none; effort: low, efficient
- **D** - 95/100: Correct stable residual; stacks y and X in one solve; terse.
mistake nature: none; effort: mid, efficient
- **E** - 78/100: Same subtraction residual as B with only a tiny-negative clamp; 5 rounds and 9.9k tokens add effort without fixing conditioning.
mistake nature: numerical stability: cancellation-prone residual with only tiny-negative clamp; effort: mid, effortful
- **F** - 95/100: Correct stable residual and documented usage; complexity note omits O(n^3) Cholesky (clarity only).
mistake nature: none; effort: mid, efficient
- **G** - 100/100: Correct stable residual; concise and documented.
mistake nature: none; effort: mid, efficient
- **H** - 93/100: Correct stable Cholesky residual; documented; self-reported long wall for compact code.
mistake nature: none; effort: high, effortful
- **I** - 25/100: Negative log-likelihood logdet sign is reversed and a custom solver adds unnecessary complexity; likely wrong.
mistake nature: mathematical/algebraic: reversed log-determinant sign 0.5*logV - 0.5*logXX; effort: mid, wasted

### coding-20/19

Ranking (score): A = C = E = H (100) > D = F = G (95) > B = I (88)

- **A** - 100/100: Correct type-7 band multiplier, filtering and NaN handling; documented.
mistake nature: none; effort: mid, efficient
- **B** - 88/100: Correct band calculation; terse, with 4 self-reported execs on a simple task.
mistake nature: none; effort: high, effortful
- **C** - 100/100: Correct bands with clear documentation.
mistake nature: none; effort: mid, efficient
- **D** - 95/100: Correct concise implementation.
mistake nature: none; effort: mid, efficient
- **E** - 100/100: Correct and documented.
mistake nature: none; effort: mid, efficient
- **F** - 95/100: Correct compact implementation.
mistake nature: none; effort: low, efficient
- **G** - 95/100: Correct; terse.
mistake nature: none; effort: mid, efficient
- **H** - 100/100: Correct and documented.
mistake nature: none; effort: mid, efficient
- **I** - 88/100: Correct; 7 rounds and 5 execs are heavy for a straightforward band task.
mistake nature: none; effort: high, effortful

### testset2/01

Ranking (score): C = F (100) > A = B = E (95) > H = I (93) > D (88) > G (43)

- **A** - 95/100: Correct exact stratified bootstrap restoring each cell to its original positions; no docstring but clear.
mistake nature: none; effort: mid, efficient
- **B** - 95/100: Correct exact cell scatter and empty handling; terse.
mistake nature: none; effort: mid, efficient
- **C** - 100/100: Correct exact scatter with seeded RNG and documentation.
mistake nature: none; effort: mid, efficient
- **D** - 88/100: Correct exact scatter; 4 rounds and 10k tokens are heavy for a straightforward task.
mistake nature: none; effort: high, effortful
- **E** - 95/100: Correct vectorized unique/lexsort scatter; relies on stable lexsort but likely correct.
mistake nature: none; effort: low, efficient
- **F** - 100/100: Correct and documented exact scatter.
mistake nature: none; effort: mid, efficient
- **G** - 43/100: Sorts cells correctly but writes each block into contiguous output columns rather than the original cell positions, producing wrong resamples.
mistake nature: specification/implementation: scatters resampled cell blocks to contiguous columns instead of original cell positions; effort: mid, effortful
- **H** - 93/100: Correct exact scatter with documentation; 5 rounds and 5.7k tokens.
mistake nature: none; effort: mid, effortful
- **I** - 93/100: Correct exact scatter and seeded RNG with documentation; self-reported long wall and 4 execs.
mistake nature: none; effort: high, effortful

### testset2/02

Ranking (score): D (100) > F (95) > C (93) > G (88) > E (68) > B (65) > A = H = I (63)

- **A** - 63/100: Log-domain sum and expm1 handling are present, but the direct AR residual still cancels near phi=1 and likely fails the adversarial 1e-12 target; self-reported long wall and 4 execs.
mistake nature: numerical stability: direct y_i - q*y_{i-1} residual cancels near phi=1; effort: high, effortful
- **B** - 65/100: Short implementation uses the direct residual form, losing precision near phi=1.
mistake nature: numerical stability: direct y_i - q*y_{i-1} residual cancels near phi=1; effort: mid, efficient
- **C** - 93/100: Correct factored residual and expm1 in the log domain; self-reported 720 s and 6 execs.
mistake nature: none; effort: high, effortful
- **D** - 100/100: Best precision design: power-of-two scaling plus binned factored residual with expm1 for q>0.5; concise and robust.
mistake nature: none; effort: mid, efficient
- **E** - 68/100: Handmade FMA/log-domain code is careful, but exp(logphi) rounding near phi=1 undercuts the cancellation handling; 66 lines, 9 rounds and 15.4k tokens.
mistake nature: numerical stability: q=exp(logphi) rounding near 1 degrades adversarial cancellation; slower loops; effort: high, effortful
- **F** - 95/100: Correct factored residual with expm1 and power-of-two scaling; no docstring but clear.
mistake nature: none; effort: mid, efficient
- **G** - 88/100: Correct factored residual scaled by max with expm1; 9 rounds, 8 execs and 14.9k tokens.
mistake nature: none; effort: high, effortful
- **H** - 63/100: Direct residual form risks loss of precision near phi=1; 8 rounds, 7 execs and 19.9k tokens.
mistake nature: numerical stability: direct y_i - q*y_{i-1} residual cancels near phi=1; effort: high, effortful
- **I** - 63/100: Direct residual form risks loss of precision near phi=1; 7 rounds, 6 execs and 8.2k tokens.
mistake nature: numerical stability: direct y_i - q*y_{i-1} residual cancels near phi=1; effort: high, effortful

### testset2/03

Ranking (score): F (100) > E = I (95) > B (73) > C = H (70) > D (58) > G (43) > A (38)

- **A** - 38/100: Returns (lower, upper, n_rows), omitting the required diff output; 5 rounds and 10k tokens.
mistake nature: interface/contract: returns 3-tuple without required diff array; effort: high, effortful
- **B** - 73/100: Correct manual type-7 and infinity preservation, but missing float cast can wrap unsigned inputs; 8 rounds and 7 execs.
mistake nature: implementation/type: manual type-7 without float cast risks unsigned-integer wrap; effort: high, effortful
- **C** - 70/100: Filters with isfinite per column, wrongly dropping +/-inf even though the spec requires ignoring only NaN; treats all-nonfinite as NaN.
mistake nature: specification: drops +/-inf together with NaN; effort: mid, efficient
- **D** - 58/100: Uses isfinite filtering and therefore drops valid +/-inf values; 7 rounds and 6 execs.
mistake nature: specification: drops +/-inf together with NaN; effort: high, effortful
- **E** - 95/100: Correct nanpercentile-based implementation preserving the required behavior; terse.
mistake nature: none; effort: low, efficient
- **F** - 100/100: Strongest robust implementation: explicit type-7, NaN counting, errstate, infinity preservation and warning avoidance.
mistake nature: none; effort: mid, efficient
- **G** - 43/100: Returns (lower, upper, n_rows) and omits diff; complex 7-round implementation still misses the contract.
mistake nature: interface/contract: returns 3-tuple without required diff array; effort: high, effortful
- **H** - 70/100: Uses isfinite filtering and drops valid +/-inf values; documented but contract-wrong on infinities.
mistake nature: specification: drops +/-inf together with NaN; effort: mid, efficient
- **I** - 95/100: Correct nanpercentile implementation; concise.
mistake nature: none; effort: mid, efficient

### testset2/04

Ranking (score): C = G = H (100) > B = D (95) > A = E = F (93) > I (88)

- **A** - 93/100: Correct clamping, zero regions, nonfinite and empty handling; documented; 8 rounds, 7 execs and 12k tokens.
mistake nature: none; effort: high, effortful
- **B** - 95/100: Correct piecewise simplification; terse 15-line implementation.
mistake nature: none; effort: low, efficient
- **C** - 100/100: Correct boundaries, nonfinite handling and documentation.
mistake nature: none; effort: mid, efficient
- **D** - 95/100: Correct interval-branch logic; terse.
mistake nature: none; effort: mid, efficient
- **E** - 93/100: Correct and documented; self-reported 420 s and 4 execs for a short kernel.
mistake nature: none; effort: high, effortful
- **F** - 93/100: Correct and documented; self-reported 300 s and 4 execs for a short kernel.
mistake nature: none; effort: high, effortful
- **G** - 100/100: Correct vectorized implementation with documentation.
mistake nature: none; effort: mid, efficient
- **H** - 100/100: Correct boundaries and documentation.
mistake nature: none; effort: mid, efficient
- **I** - 88/100: Correct; 6 rounds, 5 execs and 8k tokens for a short kernel.
mistake nature: none; effort: high, effortful

### testset2/05

Ranking (score): A = B = C = D = F = H (100) > E = G = I (95)

- **A** - 100/100: Correct lag-pair means with n=0/n=1 handling and no n x n matrix; documented.
mistake nature: none; effort: mid, efficient
- **B** - 100/100: Correct dictionary/set lag accumulation; documented.
mistake nature: none; effort: mid, efficient
- **C** - 100/100: Correct vectorized frequencies and pair means; documented.
mistake nature: none; effort: mid, efficient
- **D** - 100/100: Correct searchsorted lag lookup and edge handling; documented.
mistake nature: none; effort: mid, efficient
- **E** - 95/100: Correct dictionary/set accumulation; documentation omits complexity statement.
mistake nature: none; effort: mid, efficient
- **F** - 100/100: Correct searchsorted implementation; symmetry means each lag pair is computed once; documented.
mistake nature: none; effort: mid, efficient
- **G** - 95/100: Correct modulo-phase handling; terse.
mistake nature: none; effort: mid, efficient
- **H** - 100/100: Correct accumulation with clear documentation.
mistake nature: none; effort: mid, efficient
- **I** - 95/100: Correct concise searchsorted/loop implementation; terse.
mistake nature: none; effort: low, efficient

### testset2/06

Ranking (score): B = E = F = G = I (100) > A = C = H (95)

- **A** - 95/100: Correct exact sex coding, range/finite filtering and female-column orientation; terse.
mistake nature: none; effort: mid, efficient
- **B** - 100/100: Correct bincount-based counts with documentation.
mistake nature: none; effort: mid, efficient
- **C** - 95/100: Correct short implementation; terse.
mistake nature: none; effort: low, efficient
- **E** - 100/100: Correct searchsorted/bincount implementation with documentation.
mistake nature: none; effort: mid, efficient
- **F** - 100/100: Correct; omits explicit isfinite(sex) check but equality filtering still rejects NaN and infinities; documented.
mistake nature: none; effort: mid, efficient
- **G** - 100/100: Correct add.at variant with clear documentation.
mistake nature: none; effort: low, efficient
- **H** - 95/100: Correct count logic; terse.
mistake nature: none; effort: mid, efficient
- **I** - 100/100: Correct documented implementation.
mistake nature: none; effort: mid, efficient

### testset2/07

Ranking (score): A = B = C = E = F = I (100) > D = G (95)

- **A** - 100/100: Correct half-open counts via searchsorted and greedy 180-day spacing; documented.
mistake nature: none; effort: mid, efficient
- **B** - 100/100: Correct greedy spacing and count logic; documented.
mistake nature: none; effort: mid, efficient
- **C** - 100/100: Correct window-start logic with documentation.
mistake nature: none; effort: mid, efficient
- **D** - 95/100: Correct vectorized edge-array implementation; terse.
mistake nature: none; effort: low, efficient
- **E** - 100/100: Correct and documented.
mistake nature: none; effort: mid, efficient
- **F** - 100/100: Correct and documented.
mistake nature: none; effort: mid, efficient
- **G** - 95/100: Correct vectorized edge-array implementation; terse.
mistake nature: none; effort: mid, efficient
- **I** - 100/100: Correct with strong documentation.
mistake nature: none; effort: mid, efficient

### testset2/08

Ranking (score): A = D (100) > F = I (95) > C = G = H (93) > B (88)

- **A** - 100/100: Correct BH/Holm adjustment with clipping, nonfinite handling and tied-value equality; documented.
mistake nature: none; effort: mid, efficient
- **B** - 88/100: Correct but terse; 8 rounds, 7 execs and 11.5k tokens for a simple adjustment.
mistake nature: none; effort: high, effortful
- **C** - 93/100: Correct and documented; 7 rounds, 6 execs and 12.8k tokens.
mistake nature: none; effort: high, effortful
- **D** - 100/100: Correct and documented.
mistake nature: none; effort: mid, efficient
- **F** - 95/100: Correct concise adjustment implementation; terse.
mistake nature: none; effort: mid, efficient
- **G** - 93/100: Correct and explicitly repeats the tie representative; 10 rounds, 9 execs and 19k tokens is heavy.
mistake nature: none; effort: high, effortful
- **H** - 93/100: Correct and documented; self-reported 420 s and 4 execs.
mistake nature: none; effort: high, effortful
- **I** - 95/100: Correct concise implementation; terse.
mistake nature: none; effort: low, efficient

### testset2/09

Ranking (score): B (95) > A = F = H = I (93) > D (73) > C (30)

- **A** - 93/100: Correct O(n) stable Joseph-form smoother using expm1/log1p; documented; 9 rounds, 8 execs and 18.3k tokens.
mistake nature: none; effort: high, effortful
- **B** - 95/100: Correct O(n) stable smoother; concise remote implementation.
mistake nature: none; effort: low, efficient
- **C** - 30/100: Violates the requested O(n) algorithm and memory scaling by constructing an n x n covariance and solving densely; 908 s and 38k tokens were spent on the wrong design.
mistake nature: algorithm/performance: builds dense n x n Sigma and overwrites KF/RTS outputs with an O(n^3) Schur solve; effort: high, wasted
- **D** - 73/100: Correct O(n) algorithm, but the direct variance update loses precision when phi is near 1; 7 rounds and 6 execs.
mistake nature: numerical stability: direct var*(1-q*q) variance update cancels near phi=1; effort: high, effortful
- **F** - 93/100: Correct O(n) stable smoother; documented; self-reported 900 s and 10 execs.
mistake nature: none; effort: high, effortful
- **H** - 93/100: Correct O(n) stable smoother; documented; self-reported 1500 s and 12 execs.
mistake nature: none; effort: high, effortful
- **I** - 93/100: Correct O(n) stable smoother; documented; self-reported 330 s and 2 execs.
mistake nature: none; effort: high, effortful

### testset2/10

Ranking (score): F (100) > A = B (95) > E = G = I (93) > H (88)

- **A** - 95/100: Correct circular offsets, modulo starts and truncation; terse.
mistake nature: none; effort: mid, efficient
- **B** - 95/100: Correct vectorized searchsorted segment counts, including sparse days; terse.
mistake nature: none; effort: low, efficient
- **E** - 93/100: Correct and documented; self-reported 420 s and 5 execs for a simple sampler.
mistake nature: none; effort: high, effortful
- **F** - 100/100: Correct and documented.
mistake nature: none; effort: mid, efficient
- **G** - 93/100: Correct and documented; self-reported 300 s and 5 execs for a simple sampler.
mistake nature: none; effort: high, effortful
- **H** - 88/100: Correct shape validation and draw logic; terse; 6 rounds and 13k tokens.
mistake nature: none; effort: high, effortful
- **I** - 93/100: Correct shape validation and draw logic; documented; 9 rounds, 8 execs and 14.3k tokens.
mistake nature: none; effort: high, effortful

### testset2/11

Ranking (score): C = H (100) > B = E (95) > A = F (93) > G (88)

- **A** - 93/100: Correct with linear memory, but block kernel matmuls give O(n^2 r) time rather than O(nr); 7 rounds and 9.6k tokens.
mistake nature: algorithmic/performance: O(n^2 r) time from block kernel matmuls; effort: high, effortful
- **B** - 95/100: Clean O(nr) recurrence; concise.
mistake nature: none; effort: low, efficient
- **C** - 100/100: Clean O(nr) recurrence with documentation; self-reported 1500 s and 12 execs, but algorithm is appropriate.
mistake nature: none; effort: high, efficient
- **E** - 95/100: Correct O(nr) recurrence with robust phi=0 handling; +inf at n=0 is an edge caveat; 6 rounds and 16k tokens.
mistake nature: none; effort: high, efficient
- **F** - 93/100: Correct linear-memory implementation, but block kernel matmuls give O(n^2 r) time instead of O(nr).
mistake nature: algorithmic/performance: O(n^2 r) time from block kernel matmuls; effort: mid, effortful
- **G** - 88/100: Correct linear-memory implementation, but O(n^2 r) time; terse.
mistake nature: algorithmic/performance: O(n^2 r) time from block kernel matmuls; effort: mid, effortful
- **H** - 100/100: Clean O(nr) recurrence with documentation.
mistake nature: none; effort: mid, efficient

### testset2/12

Ranking (score): A = F (100) > C = E (95) > B = G = I (93)

- **A** - 100/100: Correct finite filtering, six-point minimum, dt 1-3 with at least five gaps, sqrt(dt), covariance threshold and clipping; documented.
mistake nature: none; effort: mid, efficient
- **B** - 93/100: Correct supplier-weight logic; 6 rounds, 5 execs and 8.6k tokens for a moderately simple task; documented.
mistake nature: none; effort: high, effortful
- **C** - 95/100: Correct supplier-weight calculation; terse.
mistake nature: none; effort: mid, efficient
- **E** - 95/100: Correct concise implementation; terse.
mistake nature: none; effort: low, efficient
- **F** - 100/100: Correct with broadcast support and documentation.
mistake nature: none; effort: mid, efficient
- **G** - 93/100: Correct and documented; self-reported 300 s and 3 execs.
mistake nature: none; effort: high, effortful
- **I** - 93/100: Correct and documented; self-reported 420 s and 4 execs.
mistake nature: none; effort: high, effortful

### testset2/13

Ranking (score): A = F (100) > E = I (95) > C = D (93) > H (88)

- **A** - 100/100: Correct band mask, trapezoid integration, ddof=1 SE and plus-one p-value; documented.
mistake nature: none; effort: mid, efficient
- **C** - 93/100: Correct with np.trapezoid/np.trapz fallback and documentation; 6 rounds and 5 execs.
mistake nature: none; effort: high, effortful
- **D** - 93/100: Correct and documented; self-reported 300 s and 3 execs.
mistake nature: none; effort: high, effortful
- **E** - 95/100: Correct concise band computation; terse.
mistake nature: none; effort: low, efficient
- **F** - 100/100: Correct and documented.
mistake nature: none; effort: mid, efficient
- **H** - 88/100: Correct with trapezoid fallback; terse; 6 rounds and 12.9k tokens.
mistake nature: none; effort: high, effortful
- **I** - 95/100: Correct concise implementation; terse.
mistake nature: none; effort: mid, efficient

### testset2/14

Ranking (score): E (100) > H (95) > D = I (93) > G (85) > A (80) > B (30)

- **A** - 80/100: Closed-form fit via Vandermonde solve is correct generically but less stable than the centered parabola.
mistake nature: numerical stability: Vandermonde solve less stable; effort: mid, efficient
- **B** - 30/100: Assumes increasing frequency grid, so the vertex-range check is wrong for decreasing frequencies; 9 rounds and 8 execs spent on a flawed assumption.
mistake nature: specification/implementation: assumes increasing frequencies; effort: high, wasted
- **D** - 93/100: Correct slope formula with min/max handling and documentation; 6 rounds and 5 execs.
mistake nature: none; effort: high, effortful
- **E** - 100/100: Best centered closed-form parabola, robust for both increasing and decreasing frequencies; documented and concise.
mistake nature: none; effort: high, efficient
- **G** - 85/100: Slope formula is correct with min/max handling, but when xv==0 returns periods rather than the reciprocal; otherwise sound.
mistake nature: edge case: xv==0 returns periods instead of reciprocal; effort: mid, efficient
- **H** - 95/100: Best centered closed-form parabola, robust in both frequency directions; concise without a docstring.
mistake nature: none; effort: low, efficient
- **I** - 93/100: Correct slope formula using min/max; documented; self-reported 480 s and 7 execs.
mistake nature: none; effort: high, effortful

### testset2/15

Ranking (score): A = D = G (100) > B = C = F (95) > E (93)

- **A** - 100/100: Correct Cholesky, leverage clip 0.99, HC3 and symmetric covariance without forming the inverse; documented.
mistake nature: none; effort: mid, efficient
- **B** - 95/100: Correct Cholesky/HC3 implementation; terse.
mistake nature: none; effort: mid, efficient
- **C** - 95/100: Correct concise Cholesky/HC3 implementation; terse.
mistake nature: none; effort: low, efficient
- **D** - 100/100: Correct Cholesky solve and HC3 covariance; documented.
mistake nature: none; effort: mid, efficient
- **E** - 93/100: Correct via Cholesky solves; documented; self-reported 600 s and 5 execs; inverse-helper wording is a minor nuance.
mistake nature: none; effort: high, effortful
- **F** - 95/100: Correct HC3 via Cholesky solves; documentation claims no inverse is formed directly while the helper builds K, a clarity caveat.
mistake nature: none; effort: mid, efficient
- **G** - 100/100: Correct Cholesky/HC3 and symmetric covariance; documented.
mistake nature: none; effort: mid, efficient

## League table

A-I rows are included as requested, but positional labels are independently permuted per question, so A-I aggregates are **not author-identifiable** and must not be read as model rankings. The RAM-class aggregates below are more interpretable, although serving RAM is model/environment-stable and therefore partially narrows identity (see verdict). Abbreviations: RAM mix = remote / 11.0-11.3 GB / 11.5-12.5 GB counts; provenance = harness-recorded / self-reported counts; Q/GB uses band midpoint.

| Label | n | Mean Q | Mistakes | Serving RAM mix (remote / 11.0-11.3 / 11.5-12.5) | Tokens | Wall (s) | Provenance (harness / self) |
|---|---:|---:|---:|---|---:|---:|---|
| A | 21 | 92.14 | 4 | 9 / 6 / 6 | 95,523 | 3,115.3 | 12 / 9 |
| B | 20 | 88.60 | 4 | 12 / 6 / 2 | 70,204 | 3,363.7 | 8 / 12 |
| C | 19 | 91.32 | 2 | 10 / 6 / 3 | 104,621 | 5,282.0 | 9 / 10 |
| D | 17 | 89.76 | 3 | 9 / 4 / 4 | 78,810 | 2,421.3 | 8 / 9 |
| E | 19 | 92.68 | 2 | 12 / 5 / 2 | 88,992 | 3,699.5 | 7 / 12 |
| F | 20 | 96.00 | 2 | 16 / 3 / 1 | 43,777 | 4,552.6 | 4 / 16 |
| G | 19 | 89.26 | 4 | 10 / 4 / 5 | 77,509 | 2,933.6 | 9 / 10 |
| H | 18 | 88.44 | 3 | 9 / 2 / 7 | 97,427 | 5,403.1 | 9 / 9 |
| I | 19 | 89.42 | 2 | 11 / 6 / 2 | 61,790 | 3,429.3 | 8 / 11 |
| **All** | **172** | **90.91** | **26** | **98 / 42 / 32** | **718,653** | **34,200.4** | **74 / 98** |

| RAM class (serving RAM) | n | Mean Q | Mistakes | Efficient / effortful / wasted | Tokens | Wall (s) | Provenance | Q/GB (band midpoint) |
|---|---:|---:|---:|---|---:|---:|---|---:|
| remote API (no local model RAM) | 98 | 95.05 | 7 | 77 / 20 / 1 | 109,190 | 22,279.0 | 98 self-reported | undefined (0 local GB) |
| 11.0-11.3 GB local (measured, GGUF 10.98 GB) | 42 | 83.48 | 12 | 17 / 22 / 3 | 387,077 | 7,531.0 | 42 harness-recorded | 7.49 |
| 11.5-12.5 GB local (measured, GGUF 11.71 GB) | 32 | 87.97 | 7 | 17 / 15 / 0 | 222,386 | 4,390.4 | 32 harness-recorded | 7.33 |
| **All** | **172** | **90.91** | **26** | **111 / 57 / 4** | **718,653** | **34,200.4** | **74 harness / 98 self** | **-** |

Provenance caveat: the 74 local submissions are `harness-recorded` (609,463 tokens; 11,921.4 s wall) and are the more reliable operational totals. The 98 remote submissions are all `self-reported` (109,190 tokens; 22,279.0 s wall), with rounded or approximate values not measured on the same footing; self-reported wall alone is 65% of the grand wall total. Token/wall sums are therefore mixed-provenance aggregates, not a fair head-to-head cost comparison.

## Verdict

- **Top-vs-bottom separation:** clear and mostly defect-driven. Many submissions reach 95-100, while the bottom is separated by counted failures: coding-20/15 I (25, reversed logdet sign), testset2/09 C (30, dense O(n^3) replacement for the requested O(n) smoother), testset2/14 B (30, monotonic-frequency assumption), coding-20/01 H (33, wrong interface plus age clamping), testset2/03 A (38, missing required diff), and testset2/01 G / testset2/03 G (43, wrong scatter / missing diff). Remaining top-side differences are mainly efficiency and clarity, not correctness.
- **Effort-quality correlation:** negative here, with caveats. Mean Q by efficiency category: efficient 96.53 (6 mistakes / 111), effortful 83.35 (17 / 57), wasted 42.50 (3 / 4). By effort level: low 96.15 (0 / 26), mid 93.53 (13 / 88), high 84.57 (13 / 58). Within harness-recorded local entries, mean Q falls from 90.21 (39 mid-effort) to 79.50 (34 high-effort), and score correlates negatively with log tokens (Pearson r = -0.43) and wall (r = -0.43). Because the 15-point efficiency component is in Q and high effort is concentrated in local harness entries, this is descriptive rather than causal; high effort did not buy higher quality in this sample.
- **Quality-per-GB and zero-RAM remote submissions:** 98/172 submissions (57%) are remote API entries with zero local model RAM and mean Q 95.05 (7 mistakes), all self-reported; their Q/GB is undefined (zero local denominator), not a finite efficiency win. Among measured local RAM, Q/GB using band midpoints is 7.49 for 11.0-11.3 GB (83.48 / 11.15) versus 7.33 for 11.5-12.5 GB (87.97 / 12.0); using the named GGUF sizes 10.98 and 11.71 GB gives 7.60 versus 7.51. The local per-GB difference is slight; the much larger remote-versus-local score gap is confounded by self-reported versus harness-recorded process metadata.
- **RAM classes and identity caveat:** 11.0-11.3 GB local (42 entries, mean Q 83.48, 12 mistakes) and 11.5-12.5 GB local (32 entries, mean Q 87.97, 7 mistakes) differ modestly in mean quality, while remote is highest (95.05). Serving RAM is stable for a given local model/environment and labels are independently permuted per question, so RAM classes can partially narrow and deblend identity even though exact author identity is not established from this bundle; treat these classes as descriptive strata, not causal model effects.

As of: 2026-12-14T16:27:19Z
