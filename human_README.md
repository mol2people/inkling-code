Inference for a local scientific coding assistant: choose ud-14g-ck as the safer default for autonomous use—highest pooled mean, fewest severe failures, no GLM major flags. Choose qwen4-12g-ck if a scientist reviews outputs and typical quality/readability matters more; it dominates answered-only comparisons and c20 but carries the missing-answer risk and more judge-flagged edge cases. 

Verdict
Observed ranking (missing = fail, 21-question mean): ud-14g-ck > qwen4-12g-ck > apex-14g-ck > swift-qwen4-12g-ck. Checker cross-check: qwen4, ud, and apex each 20/21; swift-qwen4 19/21.

Aggregate results
Arm	Pooled mean /100 (answered-only)	Mean rank	c20 / ts2	Unique 1st G/D	Major-level Qs G/D
ud-14g-ck	87.6 (87.6, n=21)	2.67	89.9 / 86.7	3 / 3	0 / 1
qwen4-12g-ck	85.1 (89.3, n=20)	2.04	92.8 / 82.0	8 / 5	0 / 3 (+1 missing)
apex-14g-ck	84.9 (84.9, n=21)	2.87	89.8 / 82.9	2 / 4	2 / 4
swift-qwen4-12g-ck	83.8 (83.8, n=21)	2.43	89.9 / 81.3	3 / 7	2 / 5