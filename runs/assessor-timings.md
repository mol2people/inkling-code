# Assessor weighting data (for weighted cross-tabulation)

Per user instruction the elapsed-time dimension is DROPPED: the session runs
over poor wifi, so wall-time on task reflects the network as much as the
assessor's thoroughness. Completion mtimes are kept below only for the record.

| assessor | launched ~ | report done | elapsed |
|---|---|---|---|
| glm (GLM-Flash #low) | ~16:53 | 17:01:40 | ~9 min |
| ds (DeepSeek #low) | ~16:53 | 17:09:35 | ~17 min |
| glmhigh (GLM-Flash #high) | ~17:05 | 17:10:48 | ~6 min |
| glmfull (GLM-5.3 #max) | ~17:00 | pending | — |
| dsmax (DeepSeek #max) | ~17:06 | pending | — |

Weighting plan at unblinding — capability dimensions only, all measured:

1. General capability, AA v5 index (from analysis/quant-pareto/family-performance.csv):
   GLM-Flash 27.8, DeepSeek-Flash 32.6, GLM-5.3 full 31.7.
2. Coding ability, deepswe (same file): GLM-Flash 63.4, DeepSeek-Flash 77.0,
   GLM-5.3 full 66.9.
3. Maths/science knowledge, gpqa (same file): GLM-Flash 91.2, DeepSeek-Flash
   92.2, GLM-5.3 full 91.7. Caveat: gpqa spans science broadly and the three
   values sit within ~1 point — this dimension has almost no discriminating
   power here; hle would be the sharper maths test but the CSV has hle for
   none of the three assessor models.
4. Scientific coding: no external benchmark rows exist for the three assessor
   models in family-performance.csv beyond deepswe, and per user instruction
   the models' own participant results in this screen (dsv41-flash-ck 21/21,
   glm53-flash-ck 20/21) are NOT used for weighting — too self-referential.
   Scientific coding is therefore covered by the deepswe dimension only.

Combined: report the unweighted agreement matrix plus three weighted matrices
(AA-, deepswe-, gpqa-weighted). If the weighted verdicts agree
with the unweighted one, the conclusion is robust to the choice of importance
measure; if not, report which assessor drives the difference.
