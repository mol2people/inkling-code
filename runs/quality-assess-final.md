# Unblinded cross-assessor analysis — blind code-quality study (final)

Five independent assessors judged the same anonymized bundle
(`runs/code-quality-blind/`, 172 samples, 21 questions, 9 arms) without knowing
author identity, grades, or reference solutions. Pure reading judgment on four
axes: correctness-from-reading, mistake taxonomy, effort/efficiency (meta.json),
clarity, plus serving-RAM as deployment cost. Reports: `runs/quality-assess-{glm,ds,glmhigh,dsmax,glmfull}.md`.
Parsed per-question rankings: `parsed-rankings.json`; label key: `key.json`.

Per-question labels are randomly permuted, so each report's own per-letter
league table is bookkeeping only; the arm-level cut below is the recoverable
comparison.

## Arm league (mean rank-position per question across all 5 assessors; lower = better)

| arm | unweighted | AA-v5-weighted | deepswe-weighted | checker grade | RAM |
|---|---|---|---|---|---|
| dsv41-flash-ck | **0.71** | 0.69 | 0.68 | 21/21 | remote (0 GB) |
| sonnet55_low | 0.74 | 0.72 | 0.72 | 21/21 | remote (0 GB) |
| opus55-medium | 1.16 | 1.10 | 1.10 | 14/14 partial | remote (0 GB) |
| glm53-flash-ck | 1.14 | 1.11 | 1.10 | 20/21 | remote (0 GB) |
| qwen38-27b-ck | 1.35 | 1.31 | 1.30 | 20/21 | remote (0 GB) |
| ud-14g-ck | 1.72 | 1.65 | 1.65 | 20/21 | ~11.5–12.5 GB local |
| apex-14g-ck | 1.90 | 1.83 | 1.82 | 20/21 | ~11.0–11.3 GB local |
| ud-14g (blind) | 2.09 | 2.03 | 2.02 | partial | ~11.5–12.5 GB local |
| apex-14g (blind) | 2.34 | 2.26 | 2.26 | 15/21 | ~11.0–11.3 GB local |

Opus is ranked only on its 14 attempted questions. Weighting weights:
AA 27.8/32.6/31.7, deepswe 63.4/77.0/66.9 for GLM-Flash / DeepSeek-Flash /
GLM-full assessors (`assessor-timings.md`; time weighting dropped per user —
poor wifi makes wall-time a network measurement).

## Assessor agreement (Spearman, 9 arms)

|  | glm | ds | glmhigh | dsmax | glmfull |
|---|---|---|---|---|---|
| glm (GLM-Flash #low) | — | +0.90 | +0.87 | +0.83 | +0.63 |
| ds (DeepSeek #low) | | — | +0.88 | +0.82 | +0.67 |
| glmhigh (GLM-Flash #high) | | | — | +0.90 | +0.83 |
| dsmax (DeepSeek #max) | | | | — | +0.87 |
| glmfull (GLM-5.3 #max) | | | | | — |

Flash assessors agree with each other at +0.82…+0.90 across families and
effort levels. GLM-full is the outlier: +0.63…+0.87 vs the others — its
sub-groupings differ (it pools the top three arms within noise and weights
spec-literalism more heavily; see its report's four borderline calls), but its
top/bottom separation agrees with the rest.

## Findings

1. **Blind reading order tracks verified grades.** Assessors never executed
   code and had no references, yet the ordering matches checker outcomes:
   both 21/21 arms on top, 20/21 API arms next, local ck arms below, the
   15/21 blind apex arm last. Mean rank-position and checker pass-count
   correlate strongly across arms.
2. **Weighting is immaterial.** AA- and deepswe-weighted tables move scores
   by ≤0.1; no verdict depends on the importance scheme.
3. **Effort did not buy quality.** All five assessors independently report
   that the highest-token submissions land mid-table; the economical top
   submissions (~44k/70k total tokens) beat the 95k–105k ones. Three heaviest
   runs in the bundle produced a method violation and unremarkable correct
   code (GLM-full's count).
4. **Mistake taxonomy converges on the checker facts.** Every assessor found
   the known defects blind (ts2 q01 scatter layout, q03 missing `diff`,
   q11 dropped `phi2`, c20 q15 sign flip, ts2 q09 dense-conditioning method
   violation, c20 q01 tuple/interface). Assessors also flagged H's `max(0, age)`
   clamp on c20 q01 — matching the Qwen API arm's real edge-case bug.
5. **All five main-path failures sit on local arms.** The remote/API
   submissions were cleaner at roughly 1/7 of the mean effort, and win
   quality-per-GB outright; no local submission's 11–12 GB bought visible
   quality over the remote arms. Caveats: remote effort figures are
   self-reported; API arms differ in scaffolding (subagent, no REPL, no 900 s
   cap) from the bench.py local arms — the local-vs-remote cut is therefore
   confounded, and the cleanest within-scaffold comparison is apex-ck vs
   ud-ck (both judged better than their own blind versions, consistent with
   the prompt-fix attribution in scorecard-14g.md).

## Verdict

Blind code-quality judgment on this scientific-Python material is reliable:
five assessors spanning two model families and three effort levels reproduce
each other's rankings (Flash pairwise +0.82–0.90) and the true grade order.
Quality separates by defect rate and algorithm choice, not by effort spent;
the remote arms delivered the best code at zero local RAM and the lowest
token cost.
