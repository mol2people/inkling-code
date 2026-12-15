# TUD:AI blind scientific-code assessment — testset2/python, 3 repeats

Judges: GLM `zai-org/GLM-5.3` (big) and DeepSeek `deepseek-ai/DeepSeek-V4.1-Flash`. 15 `testset2/python` questions, 3 independent blind repetitions per judge (45 judge-question calls per judge; 90 evaluations per arm-question where submitted). Each repeat uses an independent label permutation (A–M). Missing submissions are scored 0 and ranked last per rubric.

## Aggregate ranking (sorted by pooled mean, missing = 0)

| Rank | Arm | Submitted | Checker | Pooled mean /100 | Answered-only /100 | Mean rank | GLM mean | DeepSeek mean | 1st-place votes | Top-3 votes | Major/critical evals (non-missing) |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | `sonnet55_low` | 15/15 | 15/15 | **89.33** | 89.33 | 5.33 | 88.51 | 90.16 | 6/90 (6.7%) | 31/90 (34.4%) | 4/90 |
| 2 | `glm53-flash-ck` | 15/15 | 14/15 (fail 11) | **88.62** | 88.62 | 5.92 | 88.31 | 88.93 | 2/90 (2.2%) | 20/90 (22.2%) | 1/90 |
| 3 | `ud-14g-ck` | 15/15 | 14/15 (fail 11) | **87.80** | 87.80 | 6.44 | 87.56 | 88.04 | 7/90 (7.8%) | 17/90 (18.9%) | 3/90 |
| 4 | `dsv41-flash-ck` | 15/15 | 15/15 | **87.49** | 87.49 | 5.52 | 87.76 | 87.22 | 7/90 (7.8%) | 30/90 (33.3%) | 8/90 |
| 5 | `qwen38-27b-ck` | 15/15 | 15/15 | **87.26** | 87.26 | 5.24 | 87.11 | 87.40 | 8/90 (8.9%) | 27/90 (30.0%) | 12/90 |
| 6 | `apex-14g-ck` | 15/15 | 14/15 (fail 09) | **83.36** | 83.36 | 7.01 | 83.62 | 83.09 | 1/90 (1.1%) | 10/90 (11.1%) | 15/90 |
| 7 | `qwen4-12g-ck` | 14/15 | 14/14 | **80.46** | 86.20 | 5.88 | 80.98 | 79.93 | 9/90 (10.0%) | 29/90 (32.2%) | 13/90 |
| 8 | `swift-qwen4-12g-ck` | 15/15 | 13/15 (fail 08,10) | **78.88** | 78.88 | 7.28 | 78.24 | 79.51 | 1/90 (1.1%) | 11/90 (12.2%) | 23/90 |
| 9 | `apex-14g` | 15/15 | 11/15 (fail 01,03,11,14) | **77.64** | 77.64 | 8.14 | 76.82 | 78.47 | 1/90 (1.1%) | 5/90 (5.6%) | 26/90 |
| 10 | `qwen38-ud-iq3xxs-15g-ck` | 13/15 | 12/13 (fail 01) | **70.28** | 81.09 | 6.39 | 69.24 | 71.31 | 10/90 (11.1%) | 31/90 (34.4%) | 14/90 |
| 11 | `swift-qwen38-nanoplus-17g-ck` | 12/15 | 11/12 (fail 09) | **66.27** | 82.83 | 7.41 | 65.58 | 66.96 | 4/90 (4.4%) | 17/90 (18.9%) | 12/90 |
| 12 | `opus55-medium` | 8/15 | 8/8 | **47.73** | 89.50 | 9.32 | 46.87 | 48.60 | 1/90 (1.1%) | 8/90 (8.9%) | 0/90 |
| 13 | `ud-14g` | 5/15 | 4/5 (fail 03) | **25.50** | 76.50 | 11.13 | 25.22 | 25.78 | 1/90 (1.1%) | 3/90 (3.3%) | 8/90 |

Mean rank is average tied-rank position among 13 candidates (lower is better). Pooled mean includes 6 judge-repeat evaluations per question and scores missing answers 0. Answered-only restricts to the questions submitted by that arm.

## Per-judge aggregate

| Arm | GLM pooled | GLM answered-only | GLM mean rank | DeepSeek pooled | DeepSeek answered-only | DeepSeek mean rank |
|---|---:|---:|---:|---:|---:|---:|
| `sonnet55_low` | 88.51 | 88.51 | 5.66 | 90.16 | 90.16 | 5.01 |
| `glm53-flash-ck` | 88.31 | 88.31 | 5.76 | 88.93 | 88.93 | 6.09 |
| `ud-14g-ck` | 87.56 | 87.56 | 6.49 | 88.04 | 88.04 | 6.39 |
| `dsv41-flash-ck` | 87.76 | 87.76 | 5.28 | 87.22 | 87.22 | 5.76 |
| `qwen38-27b-ck` | 87.11 | 87.11 | 4.77 | 87.40 | 87.40 | 5.71 |
| `apex-14g-ck` | 83.62 | 83.62 | 6.92 | 83.09 | 83.09 | 7.10 |
| `qwen4-12g-ck` | 80.98 | 86.76 | 5.46 | 79.93 | 85.64 | 6.30 |
| `swift-qwen4-12g-ck` | 78.24 | 78.24 | 7.54 | 79.51 | 79.51 | 7.01 |
| `apex-14g` | 76.82 | 76.82 | 8.50 | 78.47 | 78.47 | 7.78 |
| `qwen38-ud-iq3xxs-15g-ck` | 69.24 | 79.90 | 6.43 | 71.31 | 82.28 | 6.34 |
| `swift-qwen38-nanoplus-17g-ck` | 65.58 | 81.97 | 7.23 | 66.96 | 83.69 | 7.58 |
| `opus55-medium` | 46.87 | 87.88 | 9.69 | 48.60 | 91.12 | 8.96 |
| `ud-14g` | 25.22 | 75.67 | 11.28 | 25.78 | 77.33 | 10.98 |

## Dimensions (pooled over 90 judge-repeat-question evaluations; 0-10)

| Arm | Correctness | Numerics | Clarity | Efficiency | Major/minor defect mentions |
|---|---:|---:|---:|---:|---:|
| `sonnet55_low` | 9.77 | 9.76 | 8.06 | 9.38 | 4 / 58 |
| `glm53-flash-ck` | 9.73 | 9.33 | 8.57 | 8.88 | 1 / 70 |
| `ud-14g-ck` | 9.86 | 9.53 | 8.26 | 8.31 | 3 / 75 |
| `dsv41-flash-ck` | 9.51 | 9.44 | 8.72 | 9.09 | 8 / 75 |
| `qwen38-27b-ck` | 9.47 | 9.40 | 8.73 | 9.11 | 12 / 61 |
| `apex-14g-ck` | 9.38 | 8.98 | 8.14 | 8.11 | 24 / 79 |
| `qwen4-12g-ck` | 8.83 | 8.58 | 8.06 | 8.30 | 20 / 68 |
| `swift-qwen4-12g-ck` | 8.68 | 8.54 | 8.07 | 8.46 | 26 / 74 |
| `apex-14g` | 8.54 | 8.64 | 7.94 | 8.14 | 27 / 89 |
| `qwen38-ud-iq3xxs-15g-ck` | 7.67 | 7.50 | 7.11 | 7.18 | 29 / 52 |
| `swift-qwen38-nanoplus-17g-ck` | 7.17 | 7.23 | 6.57 | 7.09 | 34 / 46 |
| `opus55-medium` | 5.31 | 5.20 | 4.20 | 4.79 | 42 / 42 |
| `ud-14g` | 2.86 | 2.99 | 2.53 | 2.56 | 69 / 32 |

## Repeat stability and judge agreement

- Inter-judge score difference (same repeat/question/arm): mean 3.69, median 2.00, max 37 points; exact rank-position match on 169/585 cells (28.9%).

| Arm | Mean within-cell score SD across 3 repeats | Mean range | Score-identical cells | Rank-identical cells |
|---|---:|---:|---:|---:|
| `sonnet55_low` | 1.58 | 3.73 | 1/30 (3.3%) | 1/30 (3.3%) |
| `glm53-flash-ck` | 1.79 | 4.10 | 1/30 (3.3%) | 4/30 (13.3%) |
| `ud-14g-ck` | 1.85 | 4.40 | 2/30 (6.7%) | 2/30 (6.7%) |
| `dsv41-flash-ck` | 2.56 | 5.93 | 1/30 (3.3%) | 1/30 (3.3%) |
| `qwen38-27b-ck` | 2.51 | 5.83 | 0/30 (0.0%) | 1/30 (3.3%) |
| `apex-14g-ck` | 2.50 | 5.83 | 2/30 (6.7%) | 2/30 (6.7%) |
| `qwen4-12g-ck` | 2.59 | 5.97 | 4/30 (13.3%) | 6/30 (20.0%) |
| `swift-qwen4-12g-ck` | 2.76 | 6.33 | 0/30 (0.0%) | 4/30 (13.3%) |
| `apex-14g` | 2.48 | 5.80 | 1/30 (3.3%) | 6/30 (20.0%) |
| `qwen38-ud-iq3xxs-15g-ck` | 2.40 | 5.40 | 6/30 (20.0%) | 6/30 (20.0%) |
| `swift-qwen38-nanoplus-17g-ck` | 1.47 | 3.43 | 6/30 (20.0%) | 10/30 (33.3%) |
| `opus55-medium` | 0.64 | 1.50 | 16/30 (53.3%) | 15/30 (50.0%) |
| `ud-14g` | 1.24 | 3.00 | 21/30 (70.0%) | 21/30 (70.0%) |

Repeat cells are (judge, question, arm); each contains 3 repetitions with independent label permutations. The 6 missing-submission cells per arm have zero score and unchanged missing rank by construction, which inflates identity rates for partial arms.

## Per-question mean scores (pooled over 2 judges × 3 repeats; missing = 0)

| Question | Submitted | `sonnet55_low` | `glm53-flash-ck` | `ud-14g-ck` | `dsv41-flash-ck` | `qwen38-27b-ck` | `apex-14g-ck` | `qwen4-12g-ck` | `swift-qwen4-12g-ck` | `apex-14g` | `qwen38-ud-iq3xxs-15g-ck` | `swift-qwen38-nanoplus-17g-ck` | `opus55-medium` | `ud-14g` | Top arm(s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| testset2/python/01 | 13/13 | 92.2 | 90.3 | 90.0 | 89.5 | 90.5 | 89.8 | 89.7 | 89.7 | 41.8 | 6.8 | 91.3 | 91.3 | 89.8 | sonnet55_low |
| testset2/python/02 | 12/13 | 90.2 | 86.2 | 88.7 | 74.2 | 77.0 | 71.3 | 93.7 | 78.0 | 76.8 | 79.3 | 0.0 | 89.5 | 72.5 | qwen4-12g-ck |
| testset2/python/03 | 13/13 | 91.2 | 91.7 | 82.3 | 82.0 | 88.3 | 76.2 | 82.3 | 88.3 | 40.3 | 93.0 | 92.3 | 91.2 | 40.8 | qwen38-ud-iq3xxs-15g-ck |
| testset2/python/04 | 12/13 | 89.8 | 90.2 | 91.3 | 90.2 | 90.8 | 88.7 | 0.0 | 89.0 | 89.0 | 90.7 | 91.5 | 90.2 | 90.8 | swift-qwen38-nanoplus-17g-ck |
| testset2/python/05 | 13/13 | 86.8 | 89.8 | 86.7 | 91.0 | 89.8 | 87.8 | 90.0 | 90.0 | 87.5 | 89.7 | 87.3 | 86.8 | 88.5 | dsv41-flash-ck |
| testset2/python/06 | 12/13 | 90.7 | 92.2 | 86.0 | 92.8 | 92.5 | 93.0 | 90.7 | 91.5 | 90.7 | 90.0 | 90.7 | 86.0 | 0.0 | apex-14g-ck |
| testset2/python/07 | 12/13 | 90.3 | 84.7 | 90.7 | 90.7 | 89.5 | 89.3 | 91.2 | 89.0 | 88.5 | 92.7 | 92.2 | 90.5 | 0.0 | qwen38-ud-iq3xxs-15g-ck |
| testset2/python/08 | 12/13 | 90.5 | 92.0 | 90.8 | 92.5 | 92.8 | 92.2 | 93.3 | 37.5 | 89.8 | 93.5 | 91.2 | 90.5 | 0.0 | qwen38-ud-iq3xxs-15g-ck |
| testset2/python/09 | 10/13 | 92.3 | 90.7 | 90.3 | 90.5 | 89.7 | 44.0 | 68.0 | 66.0 | 64.7 | 0.0 | 36.0 | 0.0 | 0.0 | sonnet55_low |
| testset2/python/10 | 10/13 | 89.8 | 83.5 | 88.7 | 92.7 | 67.7 | 86.5 | 87.8 | 34.7 | 87.7 | 59.5 | 0.0 | 0.0 | 0.0 | dsv41-flash-ck |
| testset2/python/11 | 11/13 | 89.8 | 82.5 | 82.8 | 89.5 | 90.2 | 88.7 | 74.5 | 88.8 | 82.2 | 92.2 | 51.3 | 0.0 | 0.0 | qwen38-ud-iq3xxs-15g-ck |
| testset2/python/12 | 11/13 | 72.8 | 91.0 | 90.8 | 74.0 | 76.8 | 73.3 | 75.2 | 90.5 | 91.7 | 91.3 | 89.7 | 0.0 | 0.0 | apex-14g |
| testset2/python/13 | 11/13 | 91.8 | 87.8 | 87.3 | 86.8 | 92.5 | 91.5 | 93.7 | 93.0 | 90.2 | 88.7 | 91.3 | 0.0 | 0.0 | qwen4-12g-ck |
| testset2/python/14 | 9/13 | 91.3 | 88.5 | 78.0 | 85.5 | 93.3 | 91.3 | 90.8 | 72.8 | 56.3 | 0.0 | 0.0 | 0.0 | 0.0 | qwen38-27b-ck |
| testset2/python/15 | 11/13 | 90.3 | 88.3 | 92.5 | 90.5 | 87.3 | 86.7 | 86.0 | 84.3 | 87.5 | 86.8 | 89.2 | 0.0 | 0.0 | ud-14g-ck |

## Pairwise judge preferences (all judge × repeat × question votes; ties = same rank position)

| Pair | First wins | Second wins | Ties |
|---|---:|---:|---:|
| `apex-14g` vs `apex-14g-ck` | 31 | 51 | 8 |
| `apex-14g` vs `dsv41-flash-ck` | 17 | 66 | 7 |
| `apex-14g` vs `glm53-flash-ck` | 27 | 55 | 8 |
| `apex-14g` vs `opus55-medium` | 56 | 32 | 2 |
| `apex-14g` vs `qwen38-27b-ck` | 22 | 61 | 7 |
| `apex-14g` vs `qwen38-ud-iq3xxs-15g-ck` | 38 | 42 | 10 |
| `apex-14g` vs `qwen4-12g-ck` | 24 | 59 | 7 |
| `apex-14g` vs `sonnet55_low` | 19 | 65 | 6 |
| `apex-14g` vs `swift-qwen38-nanoplus-17g-ck` | 46 | 40 | 4 |
| `apex-14g` vs `swift-qwen4-12g-ck` | 30 | 51 | 9 |
| `apex-14g` vs `ud-14g` | 65 | 19 | 6 |
| `apex-14g` vs `ud-14g-ck` | 21 | 60 | 9 |
| `apex-14g-ck` vs `dsv41-flash-ck` | 25 | 52 | 13 |
| `apex-14g-ck` vs `glm53-flash-ck` | 38 | 42 | 10 |
| `apex-14g-ck` vs `opus55-medium` | 60 | 26 | 4 |
| `apex-14g-ck` vs `qwen38-27b-ck` | 19 | 60 | 11 |
| `apex-14g-ck` vs `qwen38-ud-iq3xxs-15g-ck` | 37 | 49 | 4 |
| `apex-14g-ck` vs `qwen4-12g-ck` | 31 | 52 | 7 |
| `apex-14g-ck` vs `sonnet55_low` | 28 | 51 | 11 |
| `apex-14g-ck` vs `swift-qwen38-nanoplus-17g-ck` | 47 | 34 | 9 |
| `apex-14g-ck` vs `swift-qwen4-12g-ck` | 41 | 41 | 8 |
| `apex-14g-ck` vs `ud-14g` | 72 | 12 | 6 |
| `apex-14g-ck` vs `ud-14g-ck` | 40 | 41 | 9 |
| `dsv41-flash-ck` vs `glm53-flash-ck` | 40 | 27 | 23 |
| `dsv41-flash-ck` vs `opus55-medium` | 65 | 20 | 5 |
| `dsv41-flash-ck` vs `qwen38-27b-ck` | 30 | 37 | 23 |
| `dsv41-flash-ck` vs `qwen38-ud-iq3xxs-15g-ck` | 41 | 36 | 13 |
| `dsv41-flash-ck` vs `qwen4-12g-ck` | 43 | 34 | 13 |
| `dsv41-flash-ck` vs `sonnet55_low` | 35 | 43 | 12 |
| `dsv41-flash-ck` vs `swift-qwen38-nanoplus-17g-ck` | 53 | 26 | 11 |
| `dsv41-flash-ck` vs `swift-qwen4-12g-ck` | 51 | 29 | 10 |
| `dsv41-flash-ck` vs `ud-14g` | 78 | 7 | 5 |
| `dsv41-flash-ck` vs `ud-14g-ck` | 44 | 30 | 16 |
| `glm53-flash-ck` vs `opus55-medium` | 69 | 17 | 4 |
| `glm53-flash-ck` vs `qwen38-27b-ck` | 28 | 39 | 23 |
| `glm53-flash-ck` vs `qwen38-ud-iq3xxs-15g-ck` | 42 | 35 | 13 |
| `glm53-flash-ck` vs `qwen4-12g-ck` | 41 | 39 | 10 |
| `glm53-flash-ck` vs `sonnet55_low` | 33 | 44 | 13 |
| `glm53-flash-ck` vs `swift-qwen38-nanoplus-17g-ck` | 53 | 25 | 12 |
| `glm53-flash-ck` vs `swift-qwen4-12g-ck` | 56 | 30 | 4 |
| `glm53-flash-ck` vs `ud-14g` | 80 | 6 | 4 |
| `glm53-flash-ck` vs `ud-14g-ck` | 44 | 36 | 10 |
| `opus55-medium` vs `qwen38-27b-ck` | 18 | 65 | 7 |
| `opus55-medium` vs `qwen38-ud-iq3xxs-15g-ck` | 14 | 61 | 15 |
| `opus55-medium` vs `qwen4-12g-ck` | 16 | 70 | 4 |
| `opus55-medium` vs `sonnet55_low` | 10 | 59 | 21 |
| `opus55-medium` vs `swift-qwen38-nanoplus-17g-ck` | 15 | 57 | 18 |
| `opus55-medium` vs `swift-qwen4-12g-ck` | 29 | 55 | 6 |
| `opus55-medium` vs `ud-14g` | 40 | 8 | 42 |
| `opus55-medium` vs `ud-14g-ck` | 22 | 52 | 16 |
| `qwen38-27b-ck` vs `qwen38-ud-iq3xxs-15g-ck` | 43 | 36 | 11 |
| `qwen38-27b-ck` vs `qwen4-12g-ck` | 42 | 32 | 16 |
| `qwen38-27b-ck` vs `sonnet55_low` | 46 | 36 | 8 |
| `qwen38-27b-ck` vs `swift-qwen38-nanoplus-17g-ck` | 54 | 27 | 9 |
| `qwen38-27b-ck` vs `swift-qwen4-12g-ck` | 58 | 20 | 12 |
| `qwen38-27b-ck` vs `ud-14g` | 79 | 6 | 5 |
| `qwen38-27b-ck` vs `ud-14g-ck` | 45 | 38 | 7 |
| `qwen38-ud-iq3xxs-15g-ck` vs `qwen4-12g-ck` | 37 | 43 | 10 |
| `qwen38-ud-iq3xxs-15g-ck` vs `sonnet55_low` | 38 | 48 | 4 |
| `qwen38-ud-iq3xxs-15g-ck` vs `swift-qwen38-nanoplus-17g-ck` | 42 | 32 | 16 |
| `qwen38-ud-iq3xxs-15g-ck` vs `swift-qwen4-12g-ck` | 51 | 35 | 4 |
| `qwen38-ud-iq3xxs-15g-ck` vs `ud-14g` | 64 | 12 | 14 |
| `qwen38-ud-iq3xxs-15g-ck` vs `ud-14g-ck` | 43 | 39 | 8 |
| `qwen4-12g-ck` vs `sonnet55_low` | 37 | 46 | 7 |
| `qwen4-12g-ck` vs `swift-qwen38-nanoplus-17g-ck` | 53 | 31 | 6 |
| `qwen4-12g-ck` vs `swift-qwen4-12g-ck` | 52 | 32 | 6 |
| `qwen4-12g-ck` vs `ud-14g` | 79 | 10 | 1 |
| `qwen4-12g-ck` vs `ud-14g-ck` | 43 | 38 | 9 |
| `sonnet55_low` vs `swift-qwen38-nanoplus-17g-ck` | 45 | 28 | 17 |
| `sonnet55_low` vs `swift-qwen4-12g-ck` | 56 | 22 | 12 |
| `sonnet55_low` vs `ud-14g` | 80 | 7 | 3 |
| `sonnet55_low` vs `ud-14g-ck` | 55 | 25 | 10 |
| `swift-qwen38-nanoplus-17g-ck` vs `swift-qwen4-12g-ck` | 39 | 48 | 3 |
| `swift-qwen38-nanoplus-17g-ck` vs `ud-14g` | 65 | 11 | 14 |
| `swift-qwen38-nanoplus-17g-ck` vs `ud-14g-ck` | 32 | 42 | 16 |
| `swift-qwen4-12g-ck` vs `ud-14g` | 78 | 10 | 2 |
| `swift-qwen4-12g-ck` vs `ud-14g-ck` | 32 | 50 | 8 |
| `ud-14g` vs `ud-14g-ck` | 8 | 79 | 3 |
