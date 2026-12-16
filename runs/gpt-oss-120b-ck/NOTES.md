01 coding-20: date conversion via datetime; straightforward.
05 coding-20: vectorised variance with einsum; confident.
09 coding-20: einsum for quadratic form; careful broadcasting.
12 coding-20: loop over frequencies, uses QR and SVD; moderate.
15 coding-20: Cholesky+QR RE\ML; standard.
19 coding-20: bootstrap band computation with masking; confident.
01 testset2: grouped resampling using lexsort; confident.
02 testset2: AR(1) profile using log1p; confident.
03 testset2: input validation, percentile stats; confident.
04 testset2: analytic second derivative formula; confident.
05 testset2: Bartlett spectrum via lag map; moderate.
06 testset2: histogram binning via searchsorted; confident.
07 testset2: greedy window starts with binary search; confident.
08 testset2: BH and Holm via sort and cumulative ops; confident.
09 testset2: Kalman filter & RTS smoother; confident.
10 testset2: circular block draws with modulo; confident.
11 testset2: subspace REML using full K (memory‑heavy) but functional.
12 testset2: supplier weight with gap filtering; confident.
13 testset2: band power contrast with trapz; confident.
14 testset2: parabola fit via polyfit; confident.
15 testset2: OLS HC3 using Cholesky solves; confident.
All blind rules respected; no repository inspection beyond provided prompts.

---

## Run record

Model: `tudai/openai/gpt-oss-120b` on the TUD:AI endpoint.
Protocol: same 21-question blind screen as `runs/api-arms-protocol.md`.

- Answer mtimes are 2026-12-16 00:28–00:30 CET. Header timestamps
  (`2026-12-16T15:00`–`15:20`) are model-generated placeholders and do not
  match file mtimes.
- No files were left in the assigned scratch directory; the recorded final
  code was nevertheless graded for all 21 questions.
- Grading via `grade_check.py` → `bench.run_check`:
  - coding-20 ids 1,5,9,12,15,19: 5/6 PASS (fail: 09)
  - testset2/python ids 01–15: 9/15 PASS (fail: 02, 03, 06, 09, 11, 13)
  - Total: 14/21 PASS
