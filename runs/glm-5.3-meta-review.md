# Meta-review: Inkling 2 Mini 26.4B quant screen (coding-20 + testset2/python)

Blind comparison of two ~11 GB IQ3_XXS-class quants (APEX-I-NanoPlus vs UD-IQ3_XXS) of the
same base model, plus an APEX arm with a sanitized `check` tool. Settings identical across
arms: agentic, 10 max rounds, REPL exposed, 900 s/question, temperature 1.0, one run per
cell. All grades below were re-derived by me by running the private checkers
(`benchmarks/coding-20/private/check.py`, `benchmarks/testset2/python/private/check.py`)
against the code after each transcript's `<!-- answer -->` marker, in the benchmark's own
reference environment (Python 3.14.5, NumPy 2.4.6). My coding-20 grades reproduce the
previously reported outcomes exactly (apex 4/6, ud 5/6, apex-ck 6/6), which validates the
harness; the testset2 grades are my own.

Caveats that bound every conclusion: n = 1 per cell at temperature 1.0, so profile-level
deltas are confounded with sampling variance; the header `profile=` field reads `inkling-pi`
in all runs (a harness label), so the quant variant is identified by directory name only;
per-round thinking is logged in all runs except `runs/apex-14g/coding-20/` (reasoning
logging was enabled later), so failure attribution for that suite rests on code inspection.

## 1. Summary (per profile × suite)

| profile | suite | submitted | passed | tokens (sum) | wall (sum) | avg tok/q | avg wall/q | check calls |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| apex-14g | coding-20 | 6 | **4** (q01, q15 FAIL) | 46,890 | 985 s | 7,815 | 164 s | — |
| apex-14g | testset2/python | 15 | **11** (q01, q03, q11, q14 FAIL) | 158,906 | 2,958 s | 10,594 | 197 s | — |
| ud-14g | coding-20 | 6 | **5** (q01 FAIL) | 36,276 | 792 s | 6,046 | 132 s | — |
| ud-14g | testset2/python | 5 (of 15; run stopped after q05, q06 log empty) | **4** (q03 FAIL) | 48,184 | 943 s | 9,637 | 189 s | — |
| apex-14g-ck | coding-20 | 6 | **6** | 41,504 | 843 s | 6,917 | 140 s | 4 (all PASS) |
| apex-14g-ck | testset2/python | 15 | **14** (q09 FAIL) | 139,777 | 2,745 s | 9,318 | 183 s | 4 (all PASS) |
| ud-14g-ck | — | does not exist yet | — | — | — | — | — | — |

On the 11 questions every blind arm attempted (coding-20 6 + testset2 01–05): apex 7/11,
ud 9/11, apex-ck 11/11. On the full 21-question screen both apex arms completed: blind
15/21, ck 20/21, with disjoint failure sets (blind: c20 q01/q15, ts2 q01/q03/q11/q14;
ck: ts2 q09 only). Raw pass-rate comparisons between apex and ud are confounded: ud never
faced testset2 q06–15, which contains the hard tier (q10–15).

## 2. Per-question cross-model comparison

### coding-20 (Python subset: 01, 05, 09, 12, 15, 19)

| q | topic | apex-14g (blind) | ud-14g (blind) | apex-14g-ck (check tool) |
|---|---|---|---|---|
| 01 | ages | **FAIL** — values correct, returns `list` not `tuple` (7.4k tok/174 s) | **FAIL** — identical list-vs-tuple failure (8.7k/204 s) | PASS — returns tuple (5.0k/111 s, check PASS) |
| 05 | se | PASS — einsum, no n×n (1.6k/32 s) | PASS (1.0k/18 s, cheapest run of the screen) | PASS (1.3k/26 s, no check called) |
| 09 | power | PASS — 8 rounds of shape engineering (12.8k/272 s) | PASS — 4 rounds (4.9k/95 s) | PASS (10.0k/226 s, check PASS) |
| 12 | spectrum | PASS — SVD projection path (14.7k/325 s) | PASS (13.5k/310 s) | PASS — 9 rounds, bash mode (10.1k/199 s, no check) |
| 15 | reml | **FAIL** — sign flip on ½log\|XᵀV⁻¹X\| (6.4k/115 s) | PASS — correct derivation in round-1 thinking (4.3k/84 s) | PASS — correct +sign derived round 1 (9.9k/186 s, check PASS) |
| 19 | bands | PASS (4.0k/67 s) | PASS (3.9k/82 s) | PASS (5.1k/94 s, check PASS) |

### testset2/python

| q | topic | apex-14g (blind) | ud-14g (blind) | apex-14g-ck (check tool) |
|---|---|---|---|---|
| 01 | boot_indices | **FAIL** — concat assembly in cell-visit order (9.9k/212 s) | PASS — scatter, ambiguity explicitly weighed (10.0k/223 s) | PASS — scatter read from spec (3.0k/51 s, no check) |
| 02 | ar1_profile | PASS — log-domain + `-expm1`, mpmath dps-50 self-oracle, 8 rounds (19.9k/382 s) | PASS — log-domain + `-expm1` + Dekker-FMA residual; bash tool died rounds 6–8, submitted on earlier verification (15.4k/305 s) | PASS (8.2k/144 s, no check) |
| 03 | paired_diff | **FAIL** — returns 3-tuple `(lo, hi, nb)`, spec says `(diff, lo, hi, nb)` (8.6k/130 s) | **FAIL** — identical 3-tuple failure (10.2k/184 s) | PASS — 4-tuple (12.1k/224 s, no check) |
| 04 | rcs_d2 | PASS — clamp-to-d-knot exact zeros (12.0k/221 s) | PASS (7.8k/146 s) | PASS (8.0k/133 s, no check) |
| 05 | bt_spectrum | PASS — binned lag means, no n×n (5.7k/95 s) | PASS (4.8k/85 s) | PASS (4.6k/76 s, no check) |
| 06 | band_counts | PASS (4.9k/90 s) | not run (q06 live log empty; run abandoned) | PASS (4.7k/91 s, check PASS) |
| 07 | window_starts | PASS (3.6k/61 s) | not run | PASS (4.4k/89 s, check PASS) |
| 08 | adjust_pvalues | PASS — 10/10 rounds (cap), wrote its own `reference_adjust_pvalues` oracle (19.0k/368 s) | not run | PASS (12.8k/263 s, no check) |
| 09 | rts_smooth | PASS — Kalman + RTS + Joseph form (11.9k/204 s) | not run | **FAIL** — dense n×n Gaussian conditioning, 908.5 s (over budget), 38.1k tok, 8 rounds, **check never called** |
| 10 | circular_block_draws | PASS (14.3k/304 s) | not run | PASS (7.6k/153 s, no check) |
| 11 | reml_subspace_nll | **FAIL** — 7-parameter signature (dropped `phi2`); body reads a test-global `phi2`; self-test compares two identical implementations (9.6k/162 s) | not run | PASS — correct 8-param signature from the first draft (16.0k/260 s, check PASS) |
| 12 | supplier_weight | PASS (8.6k/153 s) | not run | PASS (3.9k/65 s, no check) |
| 13 | q_band | PASS (12.9k/257 s) | not run | PASS (4.5k/69 s, check PASS) |
| 14 | peak_refine | **FAIL** — vertex-in-span guard assumes ascending abscissa; in-domain decreasing freq grid falls into the unrefined fallback (10.9k/199 s) | not run | PASS — orientation-independent `[min,max]` span guard derived in round 1; self-tested decreasing grids via ±orientation random tests (8.2k/159 s, no check) |
| 15 | ols_hc3 | PASS (7.1k/119 s) | not run | PASS (3.7k/59 s, no check) |

## 3. Error taxonomy

Every observed failure, classified. No timeouts, no harness/container-induced failures, no
crashes-on-import; every submitted function ran, and every failure is a wrong answer
relative to the checker.

| # | run · question | class | mechanism | decisive evidence |
|---|---|---|---|---|
| 1 | apex-14g, ud-14g · c20 q01 | return-type convention (spec-reading) | Correct ages, returned as `list`; spec says "Return a tuple"; checker compares `f(d,1950)==(18,19,18)` — `list != tuple`. Both quants failed identically. ud even weighed it and chose wrong: "Maybe expected output list not tuple; returning list acceptable? Probably. Use list." (`runs/ud-14g/coding-20/01-answer.md:138`) | `runs/apex-14g/coding-20/01-answer.md:20` (`return res` on a list); re-grade shows values `(18,19,18)` etc. exactly right, type wrong |
| 2 | apex-14g · c20 q15 | wrong formula sign, masked by correlated self-verification | REML nll computed as `0.5*logV − 0.5*logXX + …` (`:34`); correct is **+**½log\|XᵀV⁻¹X\|. The model's "brute" cross-check used the same wrong sign (`:49`, `−0.5*logC`), so implementation and oracle agreed and the error was invisible. Verified: submitted − correct = −log|det(XᵀV⁻¹X)| exactly (e.g. s=0.4: +3.7695 vs log|det H| = −3.7695); the checker's case shows diff 0.1656. | `runs/apex-14g/coding-20/15-answer.md:34,49`; pilot reference `benchmarks/coding-20/private/pilot/15.py` uses `+2*np.sum(log|diag(R)|)` |
| 3 | apex-14g · ts2 q01 | output-assembly semantics (spec-reading under a real ambiguity) | Drew the right values with the right RNG call order, but assembled by concatenating cell blocks into consecutive columns in cell-visit order (`out[:, col:col+width] = choice; col += width`, `:136–137`) instead of scattering each block into the cell's own original columns. Output is an exact column permutation of the reference (`got == ref[:, perm]` is True); 316/333 cell mismatches under the checker's random-labels case. | `runs/apex-14g/testset2/python/01-answer.md:131–137`; docstring at `:116–117` asserts the wrong reading ("printed columns are filled in ascending position order") without ever testing the column-j property |
| 4 | apex-14g, ud-14g · ts2 q03 | return arity (spec-reading) | Both returned `(lo, hi, nb)`, dropping `diff`; spec: "return (diff, lo, hi, nb)". Checker unpacks 4 values → `ValueError`. Identical failure in both quants, both docstrings document the 3-tuple — a systematic reading slip of this model family, not quant noise. | `runs/apex-14g/testset2/python/03-answer.md:329`, `runs/ud-14g/testset2/python/03-answer.md:570` |
| 5 | apex-14g · ts2 q11 | interface drift + circular verification | Signature `reml_subspace_nll(z, Q, dates, v1, phi1, v2, v0)` — 7 params, `phi2` dropped (`:237`), while the body still references `phi2`, which resolved to a global set in its own test harness. Self-test compared `reml_subspace_nll_dense` vs `reml_subspace_nll` — two identical bodies — so it "passed" vacuously. Checker calls with 8 positional args → `TypeError`. | `runs/apex-14g/testset2/python/11-answer.md:237` and `:13/:85` (both bodies `for (v, phi) in [(v1, phi1), (v2, phi2)]`) |
| 6 | apex-14g · ts2 q14 | orientation edge case | Vertex-in-span guard `vertex < x0 or vertex > x2` assumes `freqs[i-1] < freqs[i+1]`. With a decreasing frequency grid (explicitly in-domain: "freqs monotone, either increasing or decreasing"), the true vertex 0.033670 lies inside [x2, x0] but `vertex > x2` fires and the code returns the unrefined `periods[i]` = 29.5 instead of 29.7. The model never tested a decreasing grid. | `runs/apex-14g/testset2/python/14-answer.md:139`; reproduced: a = −3000, vertex = 1/29.7, guard rejects it |
| 7 | apex-14g-ck · ts2 q09 | mandated-method violation + numerical conditioning, compounded by budget exhaustion and an uncalled check tool | Final answer computes both outputs by dense n×n Gaussian conditioning (`Sigmayy = Sigma + noise*np.eye(n); cov = Sigma − Sigma @ solve(Sigmayy, Sigma)`, `:655`) — exact in exact arithmetic, but on the pin case (phi = 1−1e-13, noise = 1e-12) the posterior variance ~5.45e-13 emerges from cancellation of O(1) terms: mean rel err 8.35e-5, var rel err 3.8e-4 vs the 1e-6 contract. The spec mandates Kalman + RTS + Joseph form precisely to avoid this. During exploration the model derived a wrong smoother covariance (P−JAP instead of P+J²(P_s−P_pred)), found it disagreed with its (correct) dense oracle, could not resolve the conflict, burned 38.1k tokens and 908.5 s (over the 900 s budget), never called `check` (checks=0), and submitted the dense version at the wire. | header of `runs/apex-14g-ck/testset2/python/09-answer.md`; `:494` "Budget check: ~142 s remain. Make submit happen this round"; failing case `([1,−1],[0,1],1.0,1−1e-13,1e-12)`: got 0.09094238 vs ref 0.09093479 |

Patterns: 4 of 7 failures (1, 3, 4, 5) are interface/spec-reading defects where the
algorithm and numerics were correct — the code computed the right numbers in the wrong
shape, order, or signature. Only 2 (2, 6) are genuine algorithm/numerics bugs, and both
were testable by the model's own means (an independent oracle for 2; a decreasing-grid
smoke test for 6). Failure 7 is the only stability-contract violation, and it occurred in
the arm that had the tool to catch it and didn't use it. Both quants share failures 1 and
4 verbatim, consistent with a base-model reading habit rather than quant-specific damage.

## 4. Blind vs check-tool (APEX quant)

Protocol: with `--check-tool`, the model can submit its complete current code to `check`,
which runs the real checker in a fresh sandbox and returns exactly `PASS` or `FAIL` — no
diffs, no values (`README.md` "Check-tool protocol"; `bench.py:283–290` adds "Use it to
verify before submitting" to the system prompt).

Observed usage and effect:

- **8 check calls total, all PASS, zero check-driven corrections.** coding-20: q01, q09,
  q15, q19 (4 calls); testset2: q06, q07, q11, q13 (4 calls). In every case the code was
  already correct when checked; `check` acted as confirmation, never as repair. The
  closest thing to a recovery in the ck arm — testset2 q11, where blind apex dropped the
  `phi2` parameter — was not check-driven either: the ck run wrote the correct 8-parameter
  signature in its first draft and its single check returned PASS.
- **None of the four recoveries vs blind apex was check-driven.** c20 q01: tuple returned
  from the first draft (round-2 thinking already writes `return (age_for(12,1), …)`).
  c20 q15: the +½log\|XᵀV⁻¹X\| sign derived correctly in round-1 thinking ("l_R = (n−p)/2
  log(2π) + ½[log det V + log det(X'V⁻¹X) + r]"). ts2 q11: correct 8-parameter signature
  from the first draft. ts2 q14: round-1 thinking already derives the orientation-free
  span ("closed interval spanned by three frequencies = [min(x0,x1,x2), max(...)]"), and
  the run self-tested decreasing grids via ±orientation random tests
  (`runs/apex-14g-ck/testset2/python/14-answer.md:135–183`); checks=0 throughout. With
  temperature 1.0 and one run per cell, the 15/21 → 20/21 delta is indistinguishable from
  sampling variance; the honest reading is "check confirmed, did not cause".
- **The one ck failure occurred on a question where check was never invoked.** ts2 q09
  (checks=0): the model entered a derivation loop about the RTS smoother covariance,
  received the round and budget nudges, and submitted a spec-violating dense
  implementation at 908.5 s. My re-grade shows that submission FAILs the checker — a
  single `check` call would have returned FAIL and told the model its current code was
  wrong, though whether it could have converged to the Joseph-form recursion within the
  remaining budget is unknowable. The tool is most valuable precisely where the model is
  least likely to call it: on hard questions its attention is consumed by the derivation,
  and the system-prompt nudge ("Use it to verify before submitting") was not enough —
  compliance was 8/21 questions.
- **Cost is roughly neutral-to-cheaper.** coding-20: ck 41.5k tokens/843 s vs blind
  46.9k/985 s (−12% tokens; the check substitutes for some REPL verification). testset2
  (all 15): ck 139.8k/2,745 s vs blind 158.9k/2,958 s (−12% tokens, −7% wall), despite
  q09's 38.1k-token rabbit hole (3.2× the blind run's 11.9k on the same question).
- **Verdict:** the check tool as currently used is a confirmation mechanism, not a
  correction mechanism. Its measured effect on outcomes in this screen is ~0 (all 8 calls
  PASS; the would-be catch went uncalled). The blind-vs-ck score deltas (coding-20 4/6→6/6,
  testset2 11/15→14/15) are within single-run variance and should not be quoted as a
  check-tool effect. A fair test of the tool needs either forced pre-submit checks or
  many seeds.
- Adjacent observation: `repl=no` in a header means the model never actually called the
  repl tool on that question (it used `bash`, which bench.py dispatches regardless of the
  exposed tool list) — e.g. ck coding-20 q05/q12 and ck ts2 q01. Not a defect, but worth
  knowing when reading headers. One genuine tooling hiccup: ud-14g ts2 q02's bash tool
  returned empty output for three consecutive rounds ("Shell seems dead",
  `runs/ud-14g/testset2/python/02-answer.md:95`); the model submitted on earlier partial
  verification and still passed.

## 5. Question-quality notes

Judged against the current specs (`benchmarks/*/questions.md`, `prompts.jsonl`) and the
current checkers; the private calibration notes (`testset2/python/private/calibration.md`,
"Revision pass") document an adversarial review that already fixed several issues.

- **ts2 q01 (boot_indices) — real but resolvable ambiguity.** The assembly clause packs
  the decisive semantics into one dense sentence ("Scatter each cell's block of draws into
  that cell's own columns, matching the block's columns to those ascending positions in
  order, so column j of every row holds a position drawn from the cell containing position
  j"). The final clause does pin scatter, and the checker implements exactly that, so the
  apex failure is in-spec and legitimate. But the framing invites the concat reading: a
  model that skims "one generator.choice call per cell … visit cells in ascending order"
  will naturally build rows by concatenation. Notably, ud-14g spotted the ambiguity
  unprompted and reasoned it out (`runs/ud-14g/testset2/python/01-answer.md:208–240`:
  "The spec is nearly fully deterministic except the scatter-vs-concat ambiguity … I'll
  stick with scatter"), and apex-ck paraphrased the scatter clause correctly
  (`runs/apex-14g-ck/testset2/python/01-answer.md:18–20`). Suggested fix: state the
  assembly as code ("`out[:, positions] = draws`") or add a 2-cell worked example where
  the two readings differ.
- **ts2 q14 (peak_refine) — past out-of-domain issue appears resolved.** The known past
  case (checker outside the prompt domain) matches the calibration record: the revision
  pass rewrote the spec ("first index attaining the maximum", finite entries, n ≥ 1,
  monotone either direction) and added tie-pinning cases. I re-read every case in the
  current `t14`: all inputs are in-domain (boundary peaks, non-uniform and decreasing
  grids, ties at both ends and interior). The decreasing-orientation case that apex-14g
  failed is explicitly in-domain ("either increasing or decreasing") — a fair trap, and
  one the model could have self-tested — and the ck run did exactly that (±orientation
  random tests), passing with no check call.
- **coding-20 q01 — type-strictness trap, in-spec but testing prose compliance, not
  algorithms.** "Return a tuple" is explicit and the checker's `==` against tuples is
  within it; both blind quants returned correct values in a list. If the intent is to
  measure algorithmic ability, accepting any 3-sequence would defang it; if the intent is
  interface discipline, it is doing its job — but note it produced identical failures in
  both quants, so it mostly measures a base-model reading habit.
- **ts2 q03 (paired_diff) — return signature stated once, mid-paragraph.** "…form A − B
  and return (diff, lo, hi, nb), where diff is point_a − point_b on the kept columns…".
  Both blind arms dropped `diff` and built docstrings around the 3-tuple. In-spec, but the
  tuple is easy to lose; fronting it ("Return `(diff, lo, hi, nb)`. …") would cost nothing.
- **ts2 q09 (rts_smooth) — well-designed stability contract.** The mandated
  Kalman/RTS/Joseph clause is unenforceable by inspection but enforced indirectly by the
  1e-6 tolerance at phi = 1−1e-13 / noise = 1e-12, where any dense-conditioning shortcut
  fails (negative tests in `check.py` verify both wrong implementations fail with margin).
  The ck run's failure is the trap working as intended.
- **ts2 q11 (reml_subspace_nll) — 8 positional parameters is fragile phrasing.** The spec
  lists them correctly, but a model that paraphrases the signature from memory of the
  formula ("v1·K(phi1) + v2·K(phi2) + v0·I") can drop one, as apex did. A one-line
  signature restatement in the prompt (already present) plus a checker TypeError is fair;
  no change needed, but it is the second-highest-value interface trap in the set after
  q03.
- **ts2 q02 (ar1_profile)** and **c20 q12 (spectrum)** behaved as designed: genuine
  numerical-stability traps (1e-12 relative error with phi within 1e-13 of 1 and 1e±200
  magnitudes; rank-1e-10 projection discipline) that both quants solved with real
  engineering (log-domain accumulation + `-expm1`; apex additionally self-verified
  against mpmath at dps=50, `runs/apex-14g/testset2/python/02-answer.md:195`; ud added a
  Dekker-FMA compensated residual). No ambiguity observed.

## 6. Recommendations

1. **Finish the matrix before concluding anything about quants or the check tool.** The
   decisive missing cells are ud-14g testset2 q06–15 (abandoned at q06 with an empty live
   log) and the entire ud-14g-ck arm. On current data the only per-quant differences are
   c20 q15 (REML sign: ud right, apex wrong) and ts2 q01 (scatter: ud right, apex wrong)
   — two events, both plausibly temp-1.0 noise; ud was also 23% cheaper in tokens per
   question on coding-20 (6.0k vs 7.8k) and never lost a head-to-head on the 11 common
   questions (ud 9/11 vs apex 7/11).
2. **Repeat at ≥3 seeds per cell** (temperature 1.0) for at least the questions that
   flipped between arms (c20 q01/q15 and ts2 q01 between quants; ts2 q09/q11/q14 between
   blind and ck). Every observed flip is one sample.
3. **Make the check tool load-bearing if you want to measure it.** Options: force one
   `check` before accepting `submit` (auto-check on submit, one resubmission allowed on
   FAIL); or a runner nudge at ~50% budget on unchecked questions ("call check now").
   As deployed, it measured confirmation behavior, not recovery, and its one genuine
   catch opportunity went unused.
4. **Consider a pre-submit smoke-test requirement in the prompt for interface traps**
   ("call your function the way the spec's signature states, with a fake input, before
   submitting"). Three of seven failures (ts2 q03, q11, c20 q01) would have been caught
   by a 5-second self-call; the models verified numerics diligently and interfaces not
   at all.
5. **Question edits (low cost, no semantic change):** ts2 q01 — express assembly as
   `out[:, positions] = draws` or a worked example; ts2 q03 — front the 4-tuple;
   optionally soften c20 q01 to "any ordered 3-sequence" if the type trap is unwanted.
   ts2 q14 needs nothing; its past out-of-domain checker issue is fixed in the current
   revision.
6. **Minor protocol note:** ck ts2 q09 submitted at 908.5 s, past the 900 s question
   budget (the final round is allowed to complete). If the budget is meant to be hard,
   cap the last round; if soft, record overruns in the summary stats (they currently
   inflate the ck arm's wall time).

## 7. As-of state

Written 2026-12-14 15:11 CET; all grades final for the directories that exist.
`runs/apex-14g` (coding-20 6/6, testset2 15/15); `runs/ud-14g` (coding-20 6/6; testset2
01–05 only, q06 live log empty, abandoned); `runs/apex-14g-ck` (coding-20 6/6; testset2
15/15, run finished at 15:11 — 14 PASS, q09 FAIL). `runs/ud-14g-ck` does not exist. All
grades were re-derived by running the private checkers against the code after each
`<!-- answer -->` marker; tokens/wall/rounds/execs/checks are taken from each answer
file's header line.
