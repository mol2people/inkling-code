# Blind `flash`-agent scientific-code re-judging — `testset2/python` (18 arms × 3 repeats)

Scope: all 18 run arms under `runs/` with at least one `testset2/python` submission (`247 / 270` arm-question cells; 5 newly judged arms added alongside the 13 arms from `runs/code-quality-tudai-ts2/`).

## Method and verification

- **Bundles & permutations:** `build_bundle.py` generated 3 independent random label permutations (`A`–`R` per question, seeds `20261216 + 1009 * rep`) stripping all model names, paths, timing, tokens, transcripts, and checker results. Missing submissions are represented as `[NO SUBMISSION]`.
- **Execution:** `judge_workflow.py` (`run_workflow`, 45 `flash` subagents across `rep1`–`rep3`, 0 failures, total duration 9m32s) graded every candidate on the scientific quantitative-research rubric (1. contract/spec fidelity, 2. numerical/statistical soundness, 3. scientific clarity/reproducibility, 4. complexity/memory constraints). Missing answers were scored `0`/`critical` and ranked last.
- **Checker cross-check:** `check_answers.py` graded all 18 arms against the private test suite (`checker-results.json`).
- **Correlation with private checkers:** across all 18 arms, blind answered-only mean correlates with checker pass fraction at **`r = 0.884`**, and pooled mean (missing = 0) correlates with checker pass/15 at **`r = 0.966`**.

## Combined ranking (all 18 arms)

Sorted by pooled score (missing submissions = 0). Partial arms (`<15` submitted) are penalized in `Pooled /100`; use `Ans-only /100` for quality on submitted questions (`opus55-medium` stopped at q08 and skipped the harder q09–15 tail).

| Rank | Arm | Source | Sub | Checker | Pooled /100 | Ans-only /100 | Mean rank | Maj/crit (non-miss) | Wall med (ts2) | RAM |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | `sonnet55_low` | Remote | 15/15 | 15/15 | **91.89** | 91.89 | 3.97 | 0/45 | — | 0 GB |
| 2 | `dsv41-flash-ck` | TUD:AI | 15/15 | 15/15 | **87.64** | 87.64 | 6.19 | 3/45 | — | 0 GB |
| 3 | `minimax-m31-flash-ck` | TUD:AI | 15/15 | 15/15 | **86.04** | 86.04 | 6.72 | 3/45 | — | 0 GB |
| 4 | `glm53-flash-ck` | TUD:AI | 15/15 | 14/15 (fail 11) | **85.47** | 85.47 | 7.67 | 1/45 | — | 0 GB |
| 5 | `qwen38-27b-ck` | TUD:AI | 15/15 | 15/15 | **85.22** | 85.22 | 7.10 | 6/45 | — | 0 GB |
| 6 | `llama33-70b-ck` | TUD:AI | 15/15 | 15/15 | **84.73** | 84.73 | 8.46 | 4/45 | — | 0 GB |
| 7 | `ud-14g-ck` | Local | 15/15 | 14/15 (fail 11) | **82.44** | 82.44 | 9.49 | 4/45 | 104.3 s | 14G (~11.6 GiB) |
| 8 | `qwen4-12g-ck` | Local | 14/15 | 14/14 | **78.64** | 84.26 | 8.03 | 6/45 | 149.6 s | 12G |
| 9 | `gpt-6-luna-low-ck` | Remote | 15/15 | 15/15 | **77.64** | 77.64 | 10.44 | 12/45 | — | 0 GB |
| 10 | `apex-14g-ck` | Local | 15/15 | 14/15 (fail 09) | **76.18** | 76.18 | 10.63 | 12/45 | 133.1 s | 14G (~11.3 GiB) |
| 11 | `swift-qwen4-12g-ck` | Local | 15/15 | 13/15 (fail 08,10) | **72.73** | 72.73 | 10.72 | 14/45 | 90.4 s | 12G |
| 12 | `apex-14g` *(legacy)* | Local | 15/15 | 11/15 (fail 01,03,11,14) | **68.76** | 68.76 | 11.74 | 18/45 | 198.7 s | 14G (~11.3 GiB) |
| 13 | `qwen38-ud-iq3xxs-15g-ck` | Local | 13/15 | 12/13 (fail 01) | **67.11** | 77.44 | 9.42 | 9/45 | 477.6 s | 15G (57k ctx) |
| 14 | `swift-qwen38-nanoplus-17g-ck` | Local | 12/15 | 11/12 (fail 09) | **65.11** | 81.39 | 9.29 | 6/45 | 438.1 s | 17G |
| 15 | `gemma4-26b-a4b-ck` | TUD:AI | 15/15 | 12/15 (fail 02,06,09) | **62.73** | 62.73 | 11.27 | 21/45 | — | 0 GB |
| 16 | `gpt-oss-120b-ck` | TUD:AI | 15/15 | 9/15 (fail 02,03,06,09,11,13) | **61.89** | 61.89 | 13.21 | 25/45 | — | 0 GB |
| 17 | `opus55-medium` *(partial)* | Remote | 8/15 | 8/8 | **47.84** | 89.71 | 11.32 | 0/45 | — | 0 GB |
| 18 | `ud-14g` *(legacy, partial)* | Local | 5/15 | 4/5 (fail 03) | **23.47** | 70.40 | 15.32 | 6/45 | 183.6 s | 14G (~11.6 GiB) |

## Local models (granular)

All local `-ck` arms ran under the `bench.py` agentic harness (10 rounds, REPL, 900 s/question cap). Legacy blind arms (`apex-14g`, `ud-14g`) used pre-fix question wording and are not directly comparable to `-ck` arms.

| Rank | Arm | Sub | Checker | Pooled /100 | Ans-only /100 | Mean rank | 1st / Top-3 | Maj/crit (non-miss) | Wall sum / med (ts2) | RAM |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | `ud-14g-ck` | 15/15 | 14/15 (fail 11) | **82.44** | 82.44 | 9.49 | 0/45 / 4/45 | **4/45** | 2,070 s / 104.3 s | 14G (~11.6 GiB) |
| 2 | `qwen4-12g-ck` | 14/15 | 14/14 | **78.64** | **84.26** | **8.03** | **5/45 / 13/45** | 6/45 | 2,201 s / 149.6 s | **12G** |
| 3 | `apex-14g-ck` | 15/15 | 14/15 (fail 09) | **76.18** | 76.18 | 10.63 | 0/45 / 2/45 | 12/45 | 2,745 s / 133.1 s | 14G (~11.3 GiB) |
| 4 | `swift-qwen4-12g-ck` | 15/15 | 13/15 (fail 08,10) | **72.73** | 72.73 | 10.72 | 0/45 / 0/45 | 14/45 | **1,718 s / 90.4 s** | **12G** |
| 5 | `apex-14g` *(legacy)* | 15/15 | 11/15 (fail 01,03,11,14) | **68.76** | 68.76 | 11.74 | 0/45 / 1/45 | 18/45 | 2,958 s / 198.7 s | 14G (~11.3 GiB) |
| 6 | `qwen38-ud-iq3xxs-15g-ck` | 13/15 | 12/13 (fail 01) | **67.11** | 77.44 | 9.42 | 2/45 / 10/45 | 9/45 | 7,182 s / 477.6 s | 15G (57k ctx) |
| 7 | `swift-qwen38-nanoplus-17g-ck` | 12/15 | 11/12 (fail 09) | **65.11** | 81.39 | 9.29 | 4/45 / 9/45 | 6/45 | 5,900 s / 438.1 s | 17G |
| 8 | `ud-14g` *(legacy)* | 5/15 | 4/5 (fail 03) | **23.47** | 70.40 | 15.32 | 0/45 / 1/45 | 6/45 | 943 s / 183.6 s | 14G (~11.6 GiB) |

**Local takeaway:** `ud-14g-ck` remains the strongest complete local arm (**82.44/100**, fewest major/critical defects at `4/45`, 104.3 s median/question, ~11.6 GiB allocated in Splash). `qwen4-12g-ck` beats `ud-14g-ck` on answered-only quality (**84.26/100**, mean rank **8.03**, 5/45 first-place votes) in 12 GB RAM, but dropped q04 and took ~43% longer per question (149.6 s median). Local Qwen3.8 arms (`15G`/`17G`) are >4× slower and miss multiple questions.

## TUD:AI models (granular)

TUD:AI arms ran via the subagent harness (0 GB local RAM, no REPL tool, no 900 s cap).

| Rank | Arm | Sub | Checker | Pooled /100 | Mean rank | 1st / Top-3 | Maj/crit (non-miss) | Notes |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| 1 | `dsv41-flash-ck` | 15/15 | **15/15** | **87.64** | **6.19** | **6/45 / 16/45** | 3/45 | DeepSeek-V4.1-Flash (max) |
| 2 | `minimax-m31-flash-ck` | 15/15 | **15/15** | **86.04** | 6.72 | 1/45 / 9/45 | 3/45 | MiniMax-M3.1-Flash |
| 3 | `glm53-flash-ck` | 15/15 | 14/15 (fail 11) | **85.47** | 7.67 | 1/45 / 7/45 | **1/45** | GLM-5.3-Flash (med) |
| 4 | `qwen38-27b-ck` | 15/15 | **15/15** | **85.22** | 7.10 | 0/45 / 5/45 | 6/45 | Qwen3.8-27B (med) |
| 5 | `llama33-70b-ck` | 15/15 | **15/15** | **84.73** | 8.46 | 1/45 / 5/45 | 4/45 | Llama-3.3-70B-Instruct (5-batch rerun) |
| 6 | `gemma4-26b-a4b-ck` | 15/15 | 12/15 (fail 02,06,09) | **62.73** | 11.27 | 4/45 / 9/45 | 21/45 | Gemma-4-26B-A4B-it |
| 7 | `gpt-oss-120b-ck` | 15/15 | 9/15 (fail 02,03,06,09,11,13) | **61.89** | 13.21 | 0/45 / 1/45 | 25/45 | gpt-oss-120b |

## Other remote baselines (granular)

| Rank | Arm | Sub | Checker | Pooled /100 | Ans-only /100 | Mean rank | 1st / Top-3 | Maj/crit (non-miss) | Notes |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | `sonnet55_low` | 15/15 | 15/15 | **91.89** | 91.89 | 3.97 | 6/45 / 29/45 | 0/45 | Sonnet 5.5 (low) |
| 2 | `gpt-6-luna-low-ck` | 15/15 | 15/15 | **77.64** | 77.64 | 10.44 | 0/45 / 0/45 | 12/45 | GPT-6 Luna (low) |
| 3 | `opus55-medium` *(partial)* | 8/15 | 8/8 | **47.84** | 89.71 | 11.32 | 1/45 / 10/45 | 0/45 | Opus 5.5 (med, aborted at q08) |

## Dimension breakdown (0–10, pooled over 45 evals)

| Arm | Source | Correctness | Numerics | Clarity | Efficiency | Major / minor mentions |
|---|---|---:|---:|---:|---:|---:|
| `sonnet55_low` | Remote | **9.89** | **9.71** | 8.58 | **9.58** | 0 / 35 |
| `dsv41-flash-ck` | TUD:AI | 9.44 | 9.20 | **8.96** | 8.80 | 3 / 54 |
| `minimax-m31-flash-ck` | TUD:AI | 9.38 | 9.09 | 8.67 | 8.60 | 5 / 68 |
| `glm53-flash-ck` | TUD:AI | 9.31 | 8.73 | 8.67 | 8.31 | 1 / 66 |
| `qwen38-27b-ck` | TUD:AI | 9.33 | 9.11 | 8.76 | 8.38 | 6 / 59 |
| `llama33-70b-ck` | TUD:AI | 9.53 | 9.13 | 8.16 | 7.91 | 4 / 68 |
| `ud-14g-ck` | Local | 9.58 | 9.11 | 8.18 | 7.31 | 4 / 63 |
| `qwen4-12g-ck` *(14/15)* | Local | 8.58 | 8.16 | 8.09 | 7.87 | 13 / 57 |
| `gpt-6-luna-low-ck` | Remote | 8.56 | 8.31 | 8.00 | 7.69 | 14 / 71 |
| `apex-14g-ck` | Local | 8.78 | 8.31 | 7.87 | 6.67 | 19 / 70 |
| `swift-qwen4-12g-ck` | Local | 7.93 | 7.76 | 8.16 | 7.62 | 18 / 65 |
| `gemma4-26b-a4b-ck` | TUD:AI | 6.80 | 6.91 | 7.44 | 6.73 | 48 / 54 |
| `gpt-oss-120b-ck` | TUD:AI | 6.84 | 6.84 | 7.42 | 6.64 | 41 / 77 |

## Key findings on the 5 newly judged arms

1. **`minimax-m31-flash-ck` (86.04, TUD:AI #2, Overall #3):** Strongest newcomer. Clean across 14/15 questions; only major/critical concentration is `q02` (`52.7`), where `math.log1p(phi - 1.0)` raises `ValueError` for `0 < phi <= 1.11e-16` and `y[1:] - q * y[:-1]` cancels near `phi = 1`.
2. **`llama33-70b-ck` (84.73, TUD:AI #5, Overall #6):** Solid once split into 5 batches (first pass stubbed), passing 15/15 checkers, but trails DeepSeek/MiniMax/GLM/Qwen on clarity and efficiency (`8.16`/`7.91` vs DeepSeek `8.96`/`8.80`) and has `q02` cancellation (`59.0`) plus a `hi - 1e-12` boundary bug flagged in `q13` (`78.3`).
3. **`gpt-6-luna-low-ck` (77.64, Remote, Overall #9):** Passes 15/15 hidden checks, yet ranks behind `ud-14g-ck` (`82.44`) on blind code quality (`12/45` major flags): `q02` direct `z[1:] - q * z[:-1]` cancellation (`67.0`), `q03`/`q06` missing `float64` casts (`61.7`/`72.7`), `q09` `int(t)` truncation of fractional days (`68.7`), and `q14` uncentered Vandermonde without `LinAlgError` guard (`51.0`).
4. **`gemma4-26b-a4b-ck` (62.73, TUD:AI #6, Overall #15):** Polarized (`4/45` 1st-place votes on simple questions like q11/q13/q14, `21/45` major/critical evals elsewhere). Fails to call `np.asarray(..., float64)` repeatedly, swaps sex columns in `q06`, uses `noise**2` instead of `noise` variance in `q09`, overflows/cancels in `q02`, and uses $O(n^2)$ / $O(m^2)$ Python loops in `q05`/`q07`/`q08`.
5. **`gpt-oss-120b-ck` (61.89, TUD:AI #7, Overall #16):** Last among complete arms (`25/45` major/critical evals, 9/15 checker). Explicitly forms three $n \times n$ matrices in `q11` (`25.0`), truncates `int64` dates/sex (`q06`, `q09`, `q11`), omits Joseph covariance update (`q09`), calls removed `np.trapz` (`q13`), and lacks scaling/warning suppression/clamping guards (`q02`, `q03`, `q04`).

## Files

- [summary-tables.md](summary-tables.md): full separated, complete, partial, dimension, repeat-SD, and per-question tables.
- [summary.json](summary.json): full unblinded data.
- [checker-results.json](checker-results.json): private checker outputs for all 18 arms.
- [build_bundle.py](build_bundle.py), [check_answers.py](check_answers.py), [judge_workflow.py](judge_workflow.py), [aggregate.py](aggregate.py): reproducible pipeline.
