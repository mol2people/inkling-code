# gemma4-26b-a4b-ck — run notes

Model: `tudai/google/gemma-4-26B-A4B-it` on the TUD:AI endpoint.
Protocol: same 21-question blind screen as `runs/api-arms-protocol.md`.

## Execution log

- The first subagent invocation stopped after writing only 13 answer files and
  no `NOTES.md`. Several testset2 answers (ids 04, 05, 07, 08, 09) were saved
  under `coding-20/` by mistake; their function names matched the testset2
  prompts, so they were moved to their correct `testset2/python/` paths.
- The 8 missing questions were then solved in three smaller fresh subagent
  batches: coding-20 05/09, testset2 10–12, and testset2 13–15.
- All 21 answer files now exist with line 2 `<!-- answer -->` and raw Python
  code. No placeholders or code fences remain.
- Earlier answer headers contain a placeholder timestamp
  (`2026-12-16T00:00:00Z`); actual file mtimes are 2026-12-16 00:27–00:52 CET.
- Scratch tests exist under
  `/private/var/folders/gf/1qm7gngn6hnc4q747m0q1phm0000gn/T/opencode/scratch-gemma4-26b-a4b-ck`.

## Grading

All 21 submissions were graded with `grade_check.py` → `bench.run_check`:

- coding-20 ids 1,5,9,12,15,19: 4/6 PASS (fail: 12, 15)
- testset2/python ids 01–15: 12/15 PASS (fail: 02, 06, 09)
- Total: 16/21 PASS

No per-question self-confidence notes were produced; a later subagent claimed
all 21 files existed, but only 13 were present at that point.
