# API-arm protocol — tudai models on the 21-question screen

Two arms run as bench participants via subagents, same blind protocol, graded
with the same private checkers (`grade_check.py` → `bench.run_check`) as every
other arm. Created 2026-12-14.

## Arms

| arm | model (tudai) | reasoning | runs dir | status |
|---|---|---|---|---|
| qwen38-27b-ck | Qwen/Qwen3.8-27B | medium | runs/qwen38-27b-ck/ | running |
| glm53-flash-ck | zai-org/GLM-5.3-Flash | medium | runs/glm53-flash-ck/ | running |
| dsv41-flash-ck | deepseek-ai/DeepSeek-V4.1-Flash | max | runs/dsv41-flash-ck/ | running |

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

## Results so far

### qwen38-27b-ck · coding-20 (graded 2026-12-14)

**5/6** — q01 FAIL; q05, q09, q12, q15, q19 PASS.

q01 failure mode differs from the Inkling arms: Qwen returns a proper tuple
(no list-vs-tuple trap) but fails the checker's birthday-window cases
(e.g. `ages(-32, 1950) == (18,19,18)`) — a genuine edge-case bug in its
age arithmetic.

Inkling ck arms for reference: apex-14g-ck 6/6, ud-14g-ck 6/6 on this suite.

## Status / next steps

- qwen38-27b-ck: coding-20 complete, testset2 in progress.
- glm53-flash-ck: coding-20 in progress.
- On completion: grade both fully, append rows to runs/scorecard-14g.md
  (as a separate API-arm table, not merged into the bench arms), commit.
