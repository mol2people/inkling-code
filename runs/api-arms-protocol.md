# API-arm protocol — tudai models on the 21-question screen

Two arms run as bench participants via subagents, same blind protocol, graded
with the same private checkers (`grade_check.py` → `bench.run_check`) as every
other arm. Created 2026-12-14.

## Arms

| arm | model (tudai) | reasoning | runs dir | status |
|---|---|---|---|---|
| qwen38-27b-ck | Qwen/Qwen3.8-27B | medium | runs/qwen38-27b-ck/ | **complete: 20/21** |
| glm53-flash-ck | zai-org/GLM-5.3-Flash | medium | runs/glm53-flash-ck/ | **complete: 20/21** |
| dsv41-flash-ck | deepseek-ai/DeepSeek-V4.1-Flash | max | runs/dsv41-flash-ck/ | **complete: 21/21** |
| sonnet55_low | Sonnet 5.5 (user-launched) | low | runs/sonnet55_low/ | **complete: 21/21** |
| opus55-medium | Opus 5.5 (user-launched) | medium | runs/opus55-medium/ | **partial: 14/14 passed, run aborted** |

DeepSeek-V4 Pro is not available on tudai (only on the expired opencode-go
key), so the arm is V4.1-Flash at `max` reasoning — chosen over `low` so its
thinking budget is not below the other arms' medium. The contamination rule
was part of this arm's initial instructions; the first two received it only
mid-run.

Both solve all 21 Python questions (coding-20 1,5,9,12,15,19; testset2 01–15)
under the fixed wording (post-`ac104c7`), blind (no `private/` access, no
grading feedback, no check tool), writing the same `NN-answer.md` format with
the `<!-- answer -->` marker. Scratch execution uses the project interpreter
`.micromamba/env/bin/python` locally; model inference is remote (tudai key).

## Comparability caveats vs the bench.py arms

1. **Scaffolding**: subagent harness, not bench.py's tool loop — no REPL tool,
   no hard 900 s wall cutoff (target ≤ 15 min/question by instruction),
   temperature/reasoning set by the provider variant rather than the bench
   request. Cleanest comparisons are therefore against the check-tool arms'
   *fixed wording* context, treated as approximate.
2. **Sandboxing**: bench.py arms ran inside a bench-controlled scratch dir;
   these agents have ordinary shell access, instructed to use /tmp scratch
   dirs (`/tmp/qbench`, `/tmp/glmqbench`) and forbidden to install packages.
3. **Contamination rule** (issued mid-run to both agents): they may read
   nothing under `runs/` except their own output dir, nothing in `analysis/`,
   and no per-question PASS/FAIL information. Retroactive self-report required
   in their NOTES.md if violated before the rule landed. Verification step at
   grading time: grep transcripts for reads of other arms' paths.
4. Concurrency is safe: GIL is per-process; no question is graded on wall
   time; scratch dirs and output dirs are disjoint.

## Results (final, graded 2026-12-14)

| arm | coding-20 | testset2 | total | failed |
|---|---|---|---|---|
| dsv41-flash-ck | 6/6 | 15/15 | **21/21** | — |
| sonnet55_low | 6/6 | 15/15 | **21/21** | — |
| glm53-flash-ck | 6/6 | 14/15 | **20/21** | ts2 q11 |
| qwen38-27b-ck | 5/6 | 15/15 | **20/21** | c20 q01 |
| opus55-medium | 6/6 | 8/8 | **14/14 (partial)** | — (ts2 q09–15 unattempted; run ended when the account ran out of credit) |

Failure notes:
- **c20 q01 (Qwen)**: returns a correct tuple but fails the birthday-window
  cases (e.g. `ages(-32, 1950) == (18,19,18)`) — a genuine edge-case bug in
  age arithmetic, a different mechanism from the Inkling arms' list-vs-tuple
  trap.
- **ts2 q11 (GLM-Flash)**: the same memory-contract question UD-ck failed
  (peak allocation budget). Two independent models failed it; apex-ck passed.

Self-testing verified real for all three arms via scratch-dir artifacts
(`/tmp/qbench`, `/tmp/glmqbench` 22 files, `/tmp/dsqbench`); GLM used
exact-rational arbiters, DeepSeek mpmath, Qwen independent double-precision
references. Contamination grep over all transcripts: clean. Header
`wall=`/`execs=` fields are self-reported and partly fabricated — do not use
them for cost comparisons; observed answer-write pace was ~25–95 s/question
for GLM/DeepSeek (batched) and ~1.5 min/question for Qwen.

Context vs the bench.py Inkling arms: API arms ran the fixed wording blind
without the check tool, in a subagent harness (no REPL tool, no 900 s cutoff).
Against the ck arms (20/21 both): sonnet55_low and dsv41-flash-ck match or
exceed with perfect runs; qwen38-27b-ck and glm53-flash-ck match at 20/21
with disjoint failure sets. opus55-medium passed everything it attempted
(14/14) but never reached the hard testset2 tail (q09 Kalman stability,
q11 memory contract — the questions that produced every local-quant
failure), so its partial result is not comparable to the complete arms.

## Local Qwen smoke tests (2026-12-14, one question: coding-20 id 05)

| model | budget | ctx | time | grade |
|---|---|---|---|---|
| qwen4 (ISTA-DASLab Qwen4-35B-A3B IQ3_XXS) | 12 G | 65,536 | 25 s | PASS |
| swift-qwen4 (ukisai Swift post-train) | 12 G | 65,536 | 57 s | PASS |
| swift-qwen38 (Swift-1.5-Qwen3.8 NanoPlus) | 17 G | 65,521 | 71 s | PASS |
| qwen38 (unsloth Qwen3.8-27B UD-IQ3_XXS, dense) | **15 G** | **57,329** | 94 s | PASS |

qwen38 OOMs at 12 G (needs 14.3 GB with reserves) and cannot reach 65k context
at 15 G; 57,329 is ample for this benchmark. Its UD-IQ3_XXS quant matches the
ud-14g Inkling arms' quant family — clean same-quant base-model comparison.
Runs in runs/qwen-smoke-*/.

## 2026-12-16: remaining TUD:AI chat models

**Kimi unavailable.** TUD:AI `/v1/models`, the docs model list, and the status
page exposed no Kimi/Moonshot model; direct probes of plausible Moonshot IDs
returned HTTP 403. `alias-code` currently routes to `Qwen/Qwen3.8-27B`, already
tested. No Kimi arm was therefore possible from TUD:AI.

The remaining untested TUD:AI chat models (excluding GLM/Mistral/DeepSeek per
request; Qwen already tested) were run on the same 21-question blind screen:
MiniMax-M3.1-Flash, gpt-oss-120b, Gemma-4-26B-A4B, and Llama-3.3-70B-Instruct.
Same fixed wording, subagent harness, project interpreter for scratch tests,
`NN-answer.md` with `<!-- answer -->`, and private-checker grading.

| arm | model (tudai) | coding-20 | testset2 | total | failed |
|---|---|---|---|---|---|
| minimax-m31-flash-ck | MiniMaxAI/MiniMax-M3.1-Flash | 6/6 | 15/15 | **21/21** | — |
| llama33-70b-ck | meta-llama/Llama-3.3-70B-Instruct | 6/6 | 15/15 | **21/21** | — |
| gemma4-26b-a4b-ck | google/gemma-4-26B-A4B-it | 4/6 | 12/15 | **16/21** | c20 q12,q15; ts2 q02,q06,q09 |
| gpt-oss-120b-ck | openai/gpt-oss-120b | 5/6 | 9/15 | **14/21** | c20 q09; ts2 q02,q03,q06,q09,q11,q13 |

Execution notes and caveats:

- **MiniMax**: all 21 files written at 00:52:49 CET after 94 scratch/test
  artifacts; self-reported catching and fixing five defects during independent
  testing (RTS covariance, parabola Vandermonde, HC3 solve order, circular
  block bounds, Bartlett lag products). Self-disclosed one `ls` of `runs/` that
  printed directory names only; no files opened.
- **Llama**: the first 21-question subagent wrote placeholder stubs
  (`# Your code here; pass`). The arm was rerun in five smaller batches; all
  files were overwritten with real solutions (mtimes 00:28–00:34 CET) and all
  passed.
- **Gemma**: the first pass stopped at 13 files and misplaced testset2 answers
  for ids 04,05,07,08,09 under `coding-20/`. Those files were moved unchanged
  to the matching `testset2/python/` paths; the 8 missing questions were solved
  in three smaller batches. Early headers had a placeholder `00:00:00Z`
  timestamp; actual mtimes are 00:27–00:52 CET.
- **gpt-oss**: completed in one pass (mtimes 00:28–00:30 CET), but no scratch
  test artifacts remained and header timestamps (15:00–15:20) are fabricated.
- Checker tracebacks for failures:
  - gpt-oss c20 q09 `power`: wrong quadratic-form pairing/scale; actual
    `[0.1814, 0.1377]` vs expected `[0.6473, 1.0]`.
  - gpt-oss ts2 q02 `ar1_profile`: returns `inf` where reference is finite
    (`2767.536`); Gemma ts2 q02 overflows near `phi -> 1`.
  - gpt-oss ts2 q03 `paired_diff`: `All-NaN slice encountered` RuntimeWarning
    on a degenerate case.
  - ts2 q06 `band_counts`: gpt-oss off by one at an age-edge case
    (`[[1,1],[2,3],[1,1]]` vs `[[1,1],[2,2],[1,1]]`); Gemma returns sex columns
    reversed (`[[0,3]]` vs `[[3,0]]`).
  - ts2 q09 `rts_smooth`: gpt-oss smoothed covariance off by ~4.4e-5 absolute
    (0.091 vs 0.0909); Gemma off by ~10% on the variance case.
  - gpt-oss ts2 q11 `reml_subspace_nll`: peak allocation 864 MB, violating the
    no-`n x n` memory contract.
  - gpt-oss ts2 q13 `q_band`: calls removed `np.trapz` (NumPy 2.5).
  - Gemma c20 q12 `spectrum`: large projection/partial-R² mismatch; c20 q15
    `reml`: objective 14.2206 vs 12.1725 (~16.8% error).

Per-arm notes are in `runs/<arm>/NOTES.md`; answer files are under
`runs/<arm>/{coding-20,testset2/python}/`.
