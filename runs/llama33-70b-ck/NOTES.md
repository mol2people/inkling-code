# llama33-70b-ck — run notes

Model: `tudai/meta-llama/Llama-3.3-70B-Instruct` on the TUD:AI endpoint.
Protocol: same 21-question blind screen as `runs/api-arms-protocol.md`.

## Execution log

- The first 21-question subagent invocation wrote placeholder stubs
  (`def solve_*(): pass`) instead of solving the prompts. Those files were
  rejected and not graded as a result.
- The arm was rerun in smaller fresh subagent sessions: q01 first, then four
  batches covering coding-20 05/09/12/15/19 and testset2 01–05, 06–10,
  11–15. All 21 files were overwritten with complete implementations; no
  placeholders or code fences remain.
- Scratch tests exist under
  `/private/var/folders/gf/1qm7gngn6hnc4q747m0q1phm0000gn/T/opencode/scratch-llama33-70b-ck`
  for the testset2 batches (per-question `.py`, test scripts, and bytecode).
- Answer-file mtimes are 2026-12-16 00:28–00:34 CET, after the rerun began.

## Grading

All 21 submissions were graded with `grade_check.py` → `bench.run_check`:

- coding-20 ids 1,5,9,12,15,19: 6/6 PASS
- testset2/python ids 01–15: 15/15 PASS
- Total: 21/21 PASS

No per-question self-confidence notes were produced by the model in the
batched rerun; verification is the recorded scratch tests plus the checker
grades.
