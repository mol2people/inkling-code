# Python screen · question-quality assessment (21 questions)

Meta-evaluation of the current screen: coding-20 ids 1, 5, 9, 12, 15, 19 and
testset2/python ids 1–15. Verdicts judge whether the prompt text alone
determines the checker's expected answer. Private material (checkers,
solutions, pilots) was read; no benchmark file was modified. All executions
below ran in disposable copies under the session temp directory.

## Method and evidence

- Read `benchmarks/coding-20/prompts.jsonl`, `benchmarks/testset2/python/prompts.jsonl`,
  both `private/check.py` files, the testset2 `solutions/`, the coding-20
  `pilot/` and `initial/` attempts, and both `calibration.md` files.
- Reproduced today's apex-14g grading from scratch (same sandbox mechanism as
  `bench.py run_check`): **15/21 PASS**, failures exactly at coding-20 01, 15
  and testset2 01, 03, 11, 14. The answer files carry `ts=2026-12-14T05:46`;
  the 15/21 figure is my fresh re-grade, not a read of a stored result.
- Ran the coding-20 checker on its own `pilot/` files: 1, 3, 5, 7, 9, 14, 15,
  19, 20 PASS; 10, 12, 18 FAIL — matching the archive's calibration table.
- Converted each disputed apex failure to PASS with a minimal patch that
  changes no numerics:
  - testset2 q01: `out[:, positions] = …` (scatter) instead of sequential
    packing → PASS.
  - testset2 q03: return `diff, lower, upper, n_rows` → PASS.
  - coding-20 q01: `return tuple(out)` → PASS (values were already exactly
    correct on all four checker cases).
  - testset2 q14: order-agnostic span guard (`min/max` of the three
    frequencies) → PASS.

## Verdict table

| Suite · id | Function | Verdict | Basis |
|---|---|---|---|
| c20 · 01 | `ages` | **DEFECTIVE** | Return container unpinned (checker demands tuple equality; "three integer ages" admits a list — the realized failure). "Window start" is never defined — latent semantic risk that did not bite apex. |
| c20 · 05 | `se` | FAIR | `sqrt(diag(X V Xᵀ))` is the standard object; clip and shapes pinned; −V case tested. |
| c20 · 09 | `power` | FAIR | Batch shapes, strided input, per-replicate rss division and clip all pinned; checker matches. |
| c20 · 12 | `spectrum` | FAIR | Prompt clause-by-clause determines the inline reference (transformed harmonics, pinv at 1e-10·σ_max per pair, zero-energy guard). The `pilot/12.py` alarm is a misidentification — see Corrections. |
| c20 · 15 | `reml` | FAIR | Standard REML nll (positive fixed-effect determinant); apex failed on the sign — model error. "No design-only normalization" is dense but a negative constraint the standard form satisfies. |
| c20 · 19 | `bands` | FAIR | Kept columns/rows, ddof=1 SDs, type-7 multiplier, band construction all pinned; checker matches, including both fallback cases. |
| ts2 · 01 | `boot_indices` | **DEFECTIVE** | RNG stream pinned to the call, but the destination of each cell's `(B, cell_size)` draw block in the `(B, n)` output is never stated. Checker scatters into the cell's own columns; apex packed sequentially in visit order. |
| ts2 · 02 | `ar1_profile` | FAIR | Closed-form formula, −inf case, tolerances and stress regimes all explicit; 80-digit decimal reference matches. |
| ts2 · 03 | `paired_diff` | **DEFECTIVE** | Return signature unpinned: the return sentence lists bounds + kept-row count (3 items); the checker unpacks `(diff, lo, hi, nb)`. `diff`'s presence is implied only by "NaN bounds with the same length as diff". |
| ts2 · 04 | `rcs_d2` | FAIR | Formula, clamping, exact-zero, NaN propagation and degenerate shapes all explicit; reference evaluates the same expression. |
| ts2 · 05 | `bt_spectrum` | FAIR | Lag means, `1−k/(L+1)` window, degenerate n=0/1 and the allocation cap all explicit. |
| ts2 · 06 | `band_counts` | **BORDERLINE** | "Sex must be exactly 0 or 1" reads as precondition or filter; the checker feeds sex 2.0/−1.0 and requires dropping. Natural implementations drop; the letter is ambiguous. |
| ts2 · 07 | `window_starts` | FAIR | Blocks, thresholds, greedy ≥180 spacing, tuple return and zero-start all pinned; brute-force reference. |
| ts2 · 08 | `adjust_pvalues` | FAIR | BH/Holm step-up/step-down forms, tie equality, NaN/clip handling, dtypes pinned; reference matches. |
| ts2 · 09 | `rts_smooth` | FAIR | The probabilistic model fully determines the posterior; Joseph form and 1e-6 contract stated; 60-digit reference. |
| ts2 · 10 | `circular_block_draws` | FAIR | `(pos−s) mod span` selection, rel-ordering, concatenation order, truncation all explicit. |
| ts2 · 11 | `reml_subspace_nll` | FAIR | All 8 parameters listed; S, Cholesky objective, +inf cases, memory bound explicit. Apex wrote a 7-parameter function — model error. |
| ts2 · 12 | `supplier_weight` | FAIR | Kept-index/gap logic, sqrt(dt) scaling, ddof=1, 1e-10 floor, clip and NaN conditions all explicit; ddof pinned through the floor. |
| ts2 · 13 | `q_band` | FAIR | Band tolerance, trapezoid/delta_f, row dropping, se and p formulas all explicit. |
| ts2 · 14 | `peak_refine` | **DEFECTIVE** | Checker case 1 feeds `freqs = 1/periods` with increasing periods — **decreasing** freqs — while the prompt guarantees "freqs increasing". Apex's `x0 ≤ vertex ≤ x2` guard is correct on the entire declared domain and failed only on the out-of-contract input. |
| ts2 · 15 | `ols_hc3` | FAIR | theta/resid/leverage clip/HC3/df/shapes/symmetry all pinned and negative-tested. |

**Counts: FAIR 16 · BORDERLINE 1 · DEFECTIVE 4.**

## Defective questions — detail

### testset2 q03 `paired_diff` — return arity (highest priority)

- **Defect.** "…return the type-7 2.5% and 97.5% percentiles down each
  column, ignoring NaN within a column, plus the number of kept rows" lists
  three artifacts. The checker does `diff, lo, hi, nb = f(…)` — four, in that
  order. `diff` is defined earlier ("diff is point_a − point_b on the kept
  columns") but never listed as returned; its presence is gestured at only by
  "NaN bounds with the same length as diff".
- **Severity (blind).** High. The plain reading yields a 3-tuple; a model must
  both decide `diff` is returned and guess the position. The oblique length
  hint gives maybe a 30–40% chance of the exact 4-tuple. Everything numerical
  in the question is trivial by comparison — the failure mode is pure
  interface guessing.
- **Fix (prompt).** Insert one word: "…and return **diff**, the type-7 2.5%
  and 97.5% percentiles down each column, …". Better: end with an explicit
  signature, "Return `(diff, lo, hi, nb)`", matching the house style already
  used for array shapes.

### testset2 q01 `boot_indices` — output column mapping

- **Defect.** The reproducibility contract pins everything about the stream:
  `Generator(PCG64(int(seed)))`; cells defined by the exact (label, stratum)
  pair with fields kept separate; visit order ascending by (label, stratum)
  with each array's natural order; each cell's positions listed in ascending
  index order; exactly one `choice(positions, size=(B, cell_size),
  replace=True)` per cell; dtype int64; shape `(B, n)`; empty input `(B, 0)`.
  What is **not** pinned: where each cell's `(B, cell_size)` block of draws is
  written in the `(B, n)` output. The checker's reference scatters into the
  cell's own columns (`out[:, idx] = rng_.choice(idx, …)`), which also makes
  column j hold draws from the cell owning position j; apex packed the blocks
  sequentially in visit order. Both readings consume the identical RNG stream.
- **Severity (blind).** Moderate. Scatter is the standard stratified-bootstrap
  semantics (indices aligned to positions) and fits the `(B, n)` shape, so a
  competent model plausibly lands there (~55–70%), but the prompt's heavy
  emphasis on visit order actively invites the packed layout — apex's own
  docstring says "columns are filled in ascending position order" while the
  code packed in visit order. As the suite's flagship exact-reproducibility
  item, a layout ambiguity undermines the question's purpose: it measures
  guessing, not stream fidelity.
- **Fix (prompt).** One clause: "Write each cell's block of draws at that
  cell's own columns, so column j of every row holds a position drawn from the
  cell containing position j."

### coding-20 q01 `ages` — return container (and the undefined "window")

- **Defect.** Two independent issues.
  1. **Proximate cause of the apex failure:** the prompt says "Return three
     integer ages" with no container; the checker asserts `f(d, 1950) == w`
     against a **tuple**. Apex returned a list with exactly the right values
     on all four checker cases ([18,19,18] vs (18,19,18) → False) and failed.
     `tuple(out)` alone converts the failure to PASS.
  2. **"At window start" is never defined** anywhere in the prompt (no window
     length, no anchor other than `day`). The checker only ever evaluates ages
     at `day` itself. Apex survived this by anchoring on the only date given,
     but a model that assumes a window (e.g., a 180-day window from a sibling
     question's geometry) has no textual basis to reject that reading.
- **Severity (blind).** Values near-certain (day is the only defensible
  anchor); container a coin flip. Nastiest under the sanitized check-tool
  protocol: the model's values are exactly right, so the returned FAIL points
  at nothing — a model will plausibly rewrite its date logic instead of
  trying `tuple(...)`.
- **Fix (prompt).** "Return **a tuple of** three integer ages **on the given
  day**, assuming birthdays on December 1, January 1 and December 31
  respectively, in that order." — fixes both issues in one edit. (Checker
  alternative: compare `tuple(f(d, 1950)) == w`.)

### testset2 q14 `peak_refine` — checker violates the stated input domain

- **Defect.** The prompt guarantees "freqs increasing". The checker's first
  (and pinning) case builds `periods = np.arange(25.0, 35.5, 0.5)`,
  `freqs = 1.0/periods` — **strictly decreasing** — and requires the refined
  period 29.7 at rtol 1e-10. Apex implemented the span guard as
  `vertex < x0 or vertex > x2`, which is exactly "outside the closed interval
  spanned by the three frequencies" for every input the prompt admits
  (x0 < x1 < x2 there), and returned the unrefined 29.5 — 0.67% off — only on
  the out-of-contract input. Patching the guard to `min/max` (order-agnostic,
  the same thing on the declared domain) converts the run to PASS; nothing
  else in the submission changes.
- **Severity (blind).** Moderate-high: any correct-for-the-contract
  implementation with an ordered guard fails; polyfit/min-max styles pass.
  Note the reference solution's own guard (`x.min() <= x_star <= x.max()`) is
  order-agnostic, so the checker was written for monotone-either inputs while
  the prompt promises increasing only.
- **Fix (either side; pick one).**
  - Prompt: "with freqs **monotone, either increasing or decreasing**" — the
    existing "closed interval spanned by the three frequencies" already
    specifies the order-agnostic guard, so no other wording needs to change.
  - Checker: make case 1 use increasing freqs (e.g. reverse the period grid).
  The prompt change is recommended: real period-grid data yields decreasing
  frequencies, so the domain statement, not the case, is what should move.
  Under the prompt as written, apex's code is conformant and the FAIL was
  out-of-contract; reclassification from "model error" is warranted.

### testset2 q06 `band_counts` — borderline

- "Sex must be exactly 0 or 1, with 0 male and 1 female" reads as a
  precondition under the global "Inputs are valid as specified", but the
  checker feeds sex 2.0 and −1.0 and requires zero counts (drop). The
  preceding "ignoring … any non-finite age or sex" primes the filter reading,
  and `female = (sex == 1)`, `male = (sex == 0)` implementations drop
  naturally, so the realized risk is low. One-word fix if desired: "Count
  only observations whose sex is exactly 0 or 1, with 0 male and 1 female."
  Same input-domain audit class as q14, milder.

## Corrections to the incoming defect list

1. **coding-20 q12 "reference drift" — retracted.** `private/pilot/12.py` is
   not a reference solution. The archive's own
   `coding-20/private/calibration.md` states "The pilot directory contains
   model attempts, including errors. It is not an answer key", lists q12
   among the pilot's failures, and diagnoses the exact mode ("12 mixes raw
   and residual dimensions"). My run confirms it fails **both** inline test
   cases (not just the second) with the same `matmul` shape error — and even
   without the crash it regresses on the raw harmonics' span instead of the
   transformed harmonics' span, so it is wrong twice over. There is only one
   grading reference path for the screen: `bench.py run_check` places the
   submission at `pilot/NN.py` and `test(i)` compares it against the inline
   reference in `check.py`. No drift exists; the risk is misreading `pilot/`
   as an answer key (which just happened). A one-line `private/README.md`
   ("pilot/ holds the calibration model's attempts, several intentionally
   failing; grading references live in check.py") would prevent a repeat.
   The q12 prompt itself is dense but fully determining; apex passed it.
2. **coding-20 q01 — proximate cause corrected.** The undefined "window"
   language is real but did not cause the apex failure; the values were
   exactly right. The failure was the undocumented tuple requirement. Both
   are fixed by the same one-sentence rewrite.
3. **testset2 q14 — reclassified from model error to defective.** See above;
   the 0.67% error is the checker testing outside the prompt's declared
   domain, not a parabola/abscissa misunderstanding. Apex's algorithm is
   identical to the reference's.
4. **Confirmed as model errors:** testset2 q11 (7-parameter signature vs the
   8 listed — the prompt is explicit) and coding-20 q15 (negative sign on the
   fixed-effect determinant term; the standard REML nll
   ½[(n−p)log 2π + log|V| + log|XᵀV⁻¹X| + ‖residual‖²], which both the
   checker and pilot-15 implement, fixes the sign; "no design-only
   normalization" is cryptic but only excludes a term the standard form
   lacks).

## Ranked fix list

1. **ts2 q03** — add `diff` to the return (one word). Highest blind-failure
   probability among the defects; the question is otherwise easy.
2. **ts2 q01** — state the scatter/column mapping (one clause). Restores the
   exact-reproducibility question to measuring stream fidelity.
3. **coding-20 q01** — "a tuple of … on the given day" (one sentence). Fixes
   the realized container failure and deletes the undefined "window".
4. **ts2 q14** — align domain: "freqs monotone, either direction" in the
   prompt (or fix checker case 1). Mandatory regardless of choice: the
   checker currently fails conformant implementations.
5. **ts2 q06** — "count only … exactly 0 or 1" (one word). Low realized risk;
   removes the last domain ambiguity.
6. *(optional)* **coding-20 q15** — if the owner wants zero interpretive
   load, name the sign or the Harville form; otherwise leave as legitimate
   REML-knowledge difficulty.
7. *(process)* **coding-20 private/** — one-line README that `pilot/` holds
   failed calibration attempts, to prevent future "reference drift"
   misdiagnosis.

All five wording fixes are single-clause edits that change no numerical
content, no difficulty, and no checker.

## Overall judgment

- **Prompt-determined: 16/21 (76%) clean FAIR**, +1 borderline determined in
  practice (q06) → **17/21 (81%)**. **4/21 (19%) defective** (ts2 q01, q03,
  q14; c20 q01).
- The two remaining apex failures (ts2 q11, c20 q15) are genuine model
  errors; a defensible-reading penalty of roughly 3–4 questions per 21 at
  blind single-shot is the current cost of the interface gaps. With the five
  one-line fixes, all 21 would be prompt-determined.
- Caveat: severity percentages are judgment estimates calibrated on one
  strong model (apex-14g), not measurements across models.

## Common root cause — yes, one pattern

Three of the four defects (ts2 q01, ts2 q03, c20 q01) are the same failure
class: **the numerical core is pinned to the last digit, but the return
interface — which artifacts are returned, in what type, order, and layout —
is described in prose and left to the checker to decide.** The prompts are
written from the reference implementation, whose interface is obvious to the
author; the checker then encodes unstated interface decisions (4-tuple vs
3-tuple, tuple vs list, scatter vs packed). The fourth defect (ts2 q14, with
ts2 q06 as a mild case) is the input-side dual: the checker tests inputs
outside the domain the prompt declares, because it was written against a
reference that handles more than the prompt promises.

Systemic fix, two audit items added to question authoring:

1. **Return-signature audit:** every prompt ends with an explicit return
   statement naming each artifact, its dtype/shape, and its position — the
   suites already do this rigorously for array shapes; extend it to tuples,
   scalars, and container types.
2. **Input-domain audit:** every checker input is checked against the
   prompt's stated preconditions; any input outside them either gets removed
   or forces the prompt's domain statement to widen.

The four proven minimal patches (add `diff,`; `out[:, positions]`; `tuple(out)`;
order-agnostic guard) are the signature of this pattern: interface and domain
gaps, not mathematical ambiguity.

## Applied prompt fixes (14 December 2026)

The five wording fixes below were applied on 14 December 2026 to both
`prompts.jsonl` and `questions.md` of the affected suites. No checker,
solution, pilot file or grading logic was modified. Quoted spans show the
changed text only; lead-ins are elided.

### testset2/python q01 · boot_indices — output layout

**Before**

> … make exactly one generator.choice(positions, size=(B, cell_size),
> replace=True) call per cell. Return an int64 array of shape (B, n).

**After**

> … make exactly one generator.choice(positions, size=(B, cell_size),
> replace=True) call per cell. Scatter each cell's block of draws into that
> cell's own columns, matching the block's columns to those ascending
> positions in order, so column j of every row holds a position drawn from the
> cell containing position j. Return an int64 array of shape (B, n).

Pins the checker's `out[:, idx] = rng_.choice(idx, size=(B, len(idx)),
replace=True)` scatter (block column k lands at the cell's k-th ascending
position); the generator-stream clauses are untouched.

### testset2/python q03 · paired_diff — return signature

**Before**

> For kept rows and columns form A - B and return the type-7 2.5% and 97.5%
> percentiles down each column, ignoring NaN within a column, plus the number
> of kept rows.

**After**

> For kept rows and columns form A - B and return (diff, lo, hi, nb), where
> diff is point_a - point_b on the kept columns, lo and hi are the type-7
> 2.5% and 97.5% percentiles down each column, ignoring NaN within a column,
> and nb is the number of kept rows.

Pins the checker's four-value unpack `diff, lo, hi, nb = f(…)` in that order;
the degenerate-return sentence ("NaN bounds with the same length as diff") is
unchanged and now consistent.

### testset2/python q06 · band_counts — sex filter

**Before**

> Sex must be exactly 0 or 1, with 0 male and 1 female.

**After**

> Drop observations whose sex is not exactly 0 or 1, with 0 male and 1
> female.

States the filter the checker tests (sex 2.0/-1.0 yield zero counts) instead
of an input precondition.

### testset2/python q14 · peak_refine — input domain

**Before**

> … aligned 1-D float arrays with freqs increasing; periods need not equal
> 1/freqs.

**After**

> … aligned 1-D float arrays with freqs monotone, either increasing or
> decreasing; periods need not equal 1/freqs.

Admits the checker's first case (`freqs = 1.0/periods`, strictly decreasing);
the existing "closed interval spanned by the three frequencies" wording
already specifies the order-agnostic span guard.

### coding-20 q01 · ages — container and anchor

**Before**

> Return three integer ages at window start, assuming birthdays on December
> 1, January 1 and December 31 respectively, in that order.

**After**

> Return a tuple of three integer ages on the given day, assuming birthdays
> on December 1, January 1 and December 31 respectively, in that order.

Pins the tuple the checker compares against and replaces the undefined
"window start" with the only date the prompt provides.

### Comparability

Graded before the fixes (older wording): every `apex-14g` row; the whole
`ud-14g` coding-20 leg; `ud-14g` testset2 answers 01-05 (fixed questions q01
and q03 among them, on their old wording). On the fixed prompts: the pending
`ud-14g` testset2 questions 06-15 (including q06 and q14) and any check-tool
run. No checker changed, so PASS/FAIL semantics are identical across wordings.

