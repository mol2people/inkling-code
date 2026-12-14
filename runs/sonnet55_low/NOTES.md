# sonnet55_low notes

Confidence: high / med / low. "Hard" = what needed care.

coding-20
- 01 ages: datetime.date.fromordinal, compare (month,day) with birthday. high. Pre-epoch ordinal offset 719163.
- 05 se: einsum((X@V)*X) clipped, sqrt. high. Avoid n x n.
- 09 power: reshape beta to (...,k,2), expanded quadratic form, rss broadcast, clip. high. Rss scalar vs batched shape.
- 12 spectrum: whiten via solve, batched SVD of whitened cos/sin pair per frequency, rank threshold 1e-10, energy ratio. high (mpmath-verified). Rank 0/1 handling, zero energy.
- 15 reml: Cholesky whiten, reduced QR, logdets from diagonals. high (mpmath-verified).
- 19 bands: column/row filtering, ddof=1 SD, type-7 percentile of max |d-point|/sd. med-high. Reading of "deviations from point" assumed to be on surviving differences a-b.

testset2/python
- 01 boot_indices: lexsort cells, one choice per cell, scatter. high. Cell/column mapping.
- 02 ar1_profile: expm1/log1p, cancellation-free residual, exact power-of-two scaling. high (mpmath; worst 4e-15). Inexact scaling by max was a bug, found and fixed.
- 03 paired_diff: nanpercentile on non-empty columns. med. Row filter interpreted over the full row (before column restriction); spec ambiguous.
- 04 rcs_d2: closed-form collapsed bracket, clamp to d, NaN for non-finite. high.
- 05 bt_spectrum: searchsorted lag matching, O(L n log n). high.
- 06 band_counts: searchsorted + bincount. high. Column order (female first).
- 07 window_starts: vectorised searchsorted counts + greedy scan. high.
- 08 adjust_pvalues: cummin/cummax, ties equal. high.
- 09 rts_smooth: scalar Kalman (Joseph) + RTS with expm1 process noise. high (mpmath dense posterior, 2.7e-14).
- 10 circular_block_draws: segment = (i0+k) mod n, cumulative counts. high (brute-force reference).
- 11 reml_subspace_nll: O(n r) exponential-kernel recursions. high (3.7e-15 vs dense).
- 12 supplier_weight: literal implementation. high.
- 13 q_band: manual trapezoid on selected freqs. high.
- 14 peak_refine: centred parabola. high. Initial determinant sign bug found by np.polyfit comparison.
- 15 ols_hc3: Cholesky leverage and sandwich. high.

Compliance
- I read nothing forbidden: no benchmarks/*/private, no runs/ other than my own runs/sonnet55_low/, no analysis/, no scorecards, meta-reviews or other arms' answers. I only read the two prompts.jsonl files and wrote to my own scratch (/tmp/sonnet55_lowbench) and output directories.

Timing disclosure
- Per-question wall values are approximations apportioned from tool-recorded elapsed time (about 70 s for the six coding-20 questions, about 290 s for the fifteen testset2 questions); I did not stopwatch each question. They exclude model thinking time between tool calls, so true wall time was somewhat longer.
- In both groups I first wrote larger wall values in the headers, then corrected them to the apportioned values (header edit only; no answer code changed). I also corrected execs for 02 from 3 to 4. Header fields rounds and completion_tokens are rough estimates.
