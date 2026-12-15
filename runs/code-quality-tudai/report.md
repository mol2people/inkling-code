# Independent blind code-quality assessment (TUD:AI)

Scope: four check-tool Inkling arms on 21 questions (`coding-20` ids 1, 5, 9, 12, 15, 19; `testset2/python` ids 1-15), graded as scientific-research code rather than production software.

## Method and limitations

- Blind bundle: code after `<!-- answer -->`, labels A-D randomized independently per question (`bundle.json`, `key.json`). No model, runtime, token, or timing metadata shown to judges. Missing `qwen4-12g-ck` `testset2/python/04` represented explicitly as `[NO SUBMISSION]`.
- Judges on `https://llm.scads.ai/v1`:
  - GLM-5.3 full: `zai-org/GLM-5.3` (routed as `hosted_vllm/zai-org/GLM-5.3`).
  - DeepSeek: `deepseek-ai/DeepSeek-V4.1-Flash` (the only DeepSeek exposed on TUD:AI).
  - Mistral requested via `mistralai/Mistral-Large-4` returned HTTP 403 `Model is blocked`; `mistralai/Mistral-Large-3` is unavailable for the key. No Mistral judge result exists.
- Rubric: spec/interface fidelity, mathematical and numerical soundness, scientific clarity/reproducibility, and complexity/memory constraints. Judges did not execute code or see hidden checks.
- Final results: 21/21 questions completed for each available judge using `reasoning_effort=medium`, `max_tokens=30000`, `temperature=0.0`. An earlier high/max-reasoning trial was killed and overwritten to avoid the much longer runtime; both judges' final runs are medium-effort and consistent.
- Missing answers are scored 0 by rubric. Raw judge records are in `results/glm/` and `results/deepseek/`; aggregates in `summary.json` and `summary-tables.md`.
- Judge claims below are reported as observed judge output. The "Spot checks" section is separate assistant verification, not part of the blind judging.

## Aggregate results

| Arm | GLM mean | DeepSeek mean | Pooled mean (answered-only) | Mean rank | c20 / ts2 | Unique 1st G/D | Top-2 G/D | Major-level questions G/D |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `ud-14g-ck` | 88.3 | 86.9 | **87.6** (87.6, n=21) | 2.67 | 89.9 / **86.7** | 3 / 3 | 7 / 8 | 0 / 1 |
| `qwen4-12g-ck` | 86.1 | 84.0 | 85.1 (89.3, n=20) | **2.04** | **92.8** / 82.0 | **8 / 5** | **15 / 14** | 0 / 3 (+1 missing) |
| `apex-14g-ck` | 86.0 | 83.8 | 84.9 (84.9, n=21) | 2.87 | 89.8 / 82.9 | 2 / 4 | 8 / 8 | 2 / 4 |
| `swift-qwen4-12g-ck` | 86.2 | 81.4 | 83.8 (83.8, n=21) | 2.43 | 89.9 / 81.3 | 3 / 7 | 10 / 11 | 2 / 5 |

Scores are /100; mean rank is average tied-rank position (1 = best). For `qwen4-12g-ck`, the missing answer is included as 0 in the pooled/GLM/DeepSeek means and as a critical/no-submission defect; answered-only mean across its 20 submissions is 89.3.

Inter-judge agreement: exact same rank positions on 5/21 questions; mean absolute overall-score difference 4.4 points (same scale). DeepSeek was systematically harsher on numerical-edge and spec-edge concerns. Pairwise judge-question votes (42 votes per pair): `qwen4` over `ud` 27-12 (3 ties), over `apex` 29-11 (2), over `swift` 21-15 (6); `swift` over `ud` 22-18 (2); `swift` over `apex` 25-17 (0); `ud` over `apex` 21-16 (5).

Dimension means (0-10, pooled, `qwen4` includes the missing zero): correctness/numerics `ud` 9.71/9.55, `apex` 9.40/9.12, `qwen4` 9.12/9.07, `swift` 9.05/8.98; clarity `qwen4` and `swift` 8.48, `apex` 8.10, `ud` 8.05; efficiency `swift` 8.83, `qwen4` 8.81, `ud` 8.71, `apex` 8.48.

## Findings by arm

### `ud-14g-ck` (pooled mean 87.6; safest mean/consistency)

- Only major flag: DeepSeek flagged `testset2/python/14` (parabolic peak) for solving a global Vandermonde system, which is ill-conditioned for large frequency offsets; GLM called the same implementation numerically fine for distinct nodes. The concern is real at large offsets (see spot checks), although hidden test frequencies are small.
- GLM found zero major-level defects across all 21 answers. Recurring minor complaints: almost no docstrings/comments (22 mentions), some heavy/block-dense implementations (`testset2/python/11`), occasional extra validation or copying.
- Weakest task: `testset2/python/11` scored 77/78 (ranked 4th/3rd), with both judges citing O(n^2 r) block work/transient storage against the linear-memory/efficiency intent. Previously graded screen: fails ts2 Q11; otherwise all tasks pass.
- Priority is accuracy/consistency over presentation; clarity is the lowest of the four.

### `qwen4-12g-ck` (pooled 85.1 including missing; best answered-only 89.3 and best rank 2.04)

- Missing `testset2/python/04` (critical, no submission; counted fail). Apart from this, GLM found no major-level defects; DeepSeek flagged three questions: `testset2/python/09` (process-variance cancellation near phi=1, plus overstated docstring), `testset2/python/11` (Thomas-algorithm pivot cancellation near phi=1), and `testset2/python/12` (no alignment of unequal-length vectors; docstring claims alignment).
- Strongest typical-case answer: most unique first-place and top-2 placements, highest `coding-20` mean (92.8), best documentation/clarity balance. Both judges also noted some avoidable inefficiency or shallow dtype/edge-case issues elsewhere.
- Judge split on the non-missing majors: GLM 0 vs DeepSeek 3. Spot checks did not reproduce the Q09/Q11 cancellation claims for tested near-unit-phi cases, and Q12 depends on interpreting "align the three vectors" as truncation to common length (which the prompt does not state explicitly). The Q12 alignment omission itself is visible in code.
- Previously graded screen: 20/21, with ts2 Q04 missing and all 14 available ts2 tasks passing.

### `apex-14g-ck` (pooled 84.9)

- Both judges agreed on major defects at `testset2/python/09`: the mandated KF/RTS output is discarded and replaced by O(n^3) dense Gaussian Schur conditioning with cancellation risk when noise << var; also a method/complexity constraint violation. Spot check confirmed relative errors of ~1e-4 to 3e-3 near phi=1 with tiny noise, above the 1e-6 requirement.
- Both judges also agreed on major defects at `testset2/python/02`: direct residual `y[i] - q*y[i-1]` loses precision near phi=1, violating the 1e-12 relative-error requirement; GLM also noted scalar-loop inefficiency and docstring overclaim.
- DeepSeek alone flagged `testset2/python/03` (no float64 cast; inf interpolation edge case) and `testset2/python/12` (broadcast instead of truncation alignment).
- Previously graded screen: 20/21, fails ts2 Q09. Documentation is terse; validation/comments are noisy in several tasks.

### `swift-qwen4-12g-ck` (pooled 83.8; most major defects)

- Both judges agreed on major defects at:
  - `testset2/python/02`: direct residual loses precision near phi=1; violates 1e-12 tolerance.
  - `testset2/python/10`: returns width `s*block` instead of `len(e)` and zero-pads short rows; direct shape/truncation contract violation.
- DeepSeek alone flagged `testset2/python/08` (fails to map sorted adjusted values back through the sort order, so unsorted inputs produce wrong BH/Holm values; GLM missed this entirely), `testset2/python/09` (process-variance cancellation near phi=1), and `coding-20/05` (no float64 cast; GLM called this minor).
- Previously graded screen: 19/21, fails ts2 Q08 and Q10; both are confirmed by code inspection. Despite this, pairwise votes favor swift over `ud` and `apex` on typical answers (good documentation/cleanliness), which is why rank/mean summaries look better than its severe-failure count suggests.

## Spot checks by assistant (not blind judging)

- Confirmed from source: `swift-qwen4` Q08 sorts a copy but assigns sorted outputs to original-order finite positions; wrong for unsorted inputs. Confirmed `swift-qwen4` Q10 uses `n = s * block` and zero-pads. Confirmed `swift-qwen4`/`apex-14g` Q02 direct residual cancellation, and `apex-14g` Q09 discards RTS output for dense Schur complement.
- Confirmed numerically with an independent 80-digit RTS reference: `apex-14g` Q09 has relative variance/mean errors ~1e-4 to 3e-3 in tested near-phi=1/tiny-noise cases; `swift-qwen4` and `qwen4` Q09 had errors <= ~1e-13 in the tested grid, not >1e-6. I could not reproduce DeepSeek's Q09/Q11 cancellation majors for `qwen4`/`swift` in moderate grids, though extreme inputs beyond those tested were not exhaustively searched.
- Confirmed Q14 Vandermonde conditioning is real for large offsets: at x0 = 1e6 and 1e8, vertex error was ~4e-5 and ~0.44 respectively versus exact zero for a local-coordinate fit; at typical small frequencies the error is negligible.
- Q12 "align" semantics are underspecified; truncation to common length is the conventional interpretation, and `qwen4` performs no alignment while `apex` broadcasts. Q11 hidden test failure for `ud` is consistent with its O(n^2 r) block memory/time (bounded block but large peak allocation).

## Verdict

**Observed ranking under the stated rule (mean over 21 questions, missing = fail):** `ud-14g-ck` (87.6) > `qwen4-12g-ck` (85.1; 89.3 answered-only) > `apex-14g-ck` (84.9) > `swift-qwen4-12g-ck` (83.8). Checker cross-check: `qwen4`, `ud`, and `apex` each 20/21 (with `qwen4` missing Q04, `ud` failing Q11, `apex` failing Q09); `swift-qwen4` 19/21 (Q08, Q10).

**Inference for a local scientific coding assistant:** the decision is between `ud-14g-ck` and `qwen4-12g-ck`, not a clean win for either. `ud-14g-ck` is the safer default on reliability: highest pooled mean, no GLM major-level defects, fewer severe failures, and only one judge-flagged numerical edge risk. `qwen4-12g-ck` is the stronger typical-case assistant when it answers (best answered-only mean, best mean rank, most top placements, highest coding-20 score, better documentation), but the missing answer and DeepSeek's edge-case flags make it riskier for autonomous use. If failure/missing coverage is costly, pick `ud-14g-ck`; if answers are reviewed by a scientist and typical quality/readability matters more, `qwen4-12g-ck` is defensible first choice. `apex-14g-ck` and `swift-qwen4-12g-ck` are not recommended as primary local scientific assistants given confirmed method/shape/numerical defects and lower pooled scores.
