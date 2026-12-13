# One-off calibration

Only ../prompts.jsonl or ../questions.md goes to the solver. Each JSONL row repeats the instructions. No tools, evaluation code, source files or data are required. The pilot used file access for reading prompts and submitting answers only.

GPT-5.6 Luna, low effort. First draft rejected after all ten hard items failed. Second blind batch used revised questions. Q11 received a further algorithm hint after a quadratic answer and was resubmitted by a fresh agent. The final score combines first attempts on the selected versions. This is in-sample difficulty calibration, not an independent estimate of model accuracy. Each item requires working code and the stated constraints. Executed checks and inspection take precedence over model grading.

| Tier | Passed | Failed |
|---|---:|---|
| Easy | 5/5 | None |
| Medium | 4/5 | 10 |
| Hard | 5/10 | 12, 16, 17, 18, 20 |

10 underflows before the square root at minimum positive double variance and correlation next below one. 12 mixes raw and residual dimensions. 16 fails Go compilation. 17 breaks donor identity across arms. 18 is a zero stub. 20 uses quadratic work and returns 2 instead of about 2.220446 for the near-unit cancellation case.

## Source map

These are adaptations and extensions. The methods come from Python. The C, R and Go tasks are ports or new exercises. No participant records were copied.

| IDs | Local source under src/repro |
|---|---|
| 01, 03, 04, 06, 11 | datenspende_infradian_repro 2550324, vendor/upstream/common.py, age, capacity, hash, quota and window functions |
| 02, 05, 07, 09 | REPRO e141906, core/longitudinal.py:113, bootstrap.py:127, reml.py:94, primitives.py:334 |
| 08, 13, 17 | datenspende_infradian_repro, vendor/multisource/matched.py:411 and bootstrap.py:147 and :71 |
| 10, 14 | datenspende_infradian_repro, vendor/upstream/02_compute_endpoints_and_nulls.py:353 and :194 |
| 12, 15, 16 | REPRO core/spectra.py:194, reml.py:165, matched.py:76 |
| 18, 19, 20 | Extensions of REPRO core/ssm.py:509, paired curves in infradian matched.py:411 and REPRO core/primitives.py:350 |

The pilot directory contains model attempts, including errors. It is not an answer key. The checks are targeted examples, not exhaustive verification.
