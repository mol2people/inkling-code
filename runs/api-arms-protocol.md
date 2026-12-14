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
