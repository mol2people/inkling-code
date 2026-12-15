# TUD:AI blind code-quality assessment

Models: GLM `zai-org/GLM-5.3`; DeepSeek `deepseek-ai/DeepSeek-V4.1-Flash` (the only DeepSeek exposed on TUD:AI; Mistral-Large-4 returned HTTP 403 'Model is blocked').

## Per-judge aggregate (mean over 21 questions; missing answer scored 0)

| Arm | Judge | Mean /100 (answered-only) | Mean rank | c20 / ts2 | Wins | Top-2 | Major / minor defects |
|---|---|---:|---:|---:|---:|---:|---:|
| `ud-14g-ck` | glm | 88.3 (88.3, n=21) | 2.71 | 89.7 / 87.8 | 3 | 7 | 0 / 27 |
| `ud-14g-ck` | deepseek | 86.9 (86.9, n=21) | 2.62 | 90.2 / 85.5 | 3 | 8 | 1 / 26 |
| **`ud-14g-ck`** | **pooled** | **87.6 (87.6, n=21)** | **2.67** | **89.9 / 86.7** | 4 any / 2 both | | |
| `qwen4-12g-ck` | glm | 86.1 (90.4, n=20) | 1.88 | 92.5 / 83.5 | 8 | 15 | 1 / 19 |
| `qwen4-12g-ck` | deepseek | 84.0 (88.2, n=20) | 2.19 | 93.2 / 80.4 | 5 | 14 | 5 / 15 |
| **`qwen4-12g-ck`** | **pooled** | **85.1 (89.3, n=20)** | **2.04** | **92.8 / 82.0** | 10 any / 3 both | | |
| `apex-14g-ck` | glm | 86.0 (86.0, n=21) | 2.93 | 89.0 / 84.8 | 2 | 8 | 3 / 27 |
| `apex-14g-ck` | deepseek | 83.8 (83.8, n=21) | 2.81 | 90.7 / 81.1 | 4 | 8 | 7 / 19 |
| **`apex-14g-ck`** | **pooled** | **84.9 (84.9, n=21)** | **2.87** | **89.8 / 82.9** | 5 any / 1 both | | |
| `swift-qwen4-12g-ck` | glm | 86.2 (86.2, n=21) | 2.48 | 91.2 / 84.2 | 3 | 10 | 3 / 21 |
| `swift-qwen4-12g-ck` | deepseek | 81.4 (81.4, n=21) | 2.38 | 88.7 / 78.5 | 7 | 11 | 6 / 19 |
| **`swift-qwen4-12g-ck`** | **pooled** | **83.8 (83.8, n=21)** | **2.43** | **89.9 / 81.3** | 7 any / 3 both | | |

## Dimension means (pooled across judges, 0-10)

| Arm | Correctness | Numerics | Clarity | Efficiency | Overall /100 |
|---|---:|---:|---:|---:|---:|
| `ud-14g-ck` | 9.71 | 9.55 | 8.05 | 8.71 | 87.6 |
| `qwen4-12g-ck` | 9.12 | 9.07 | 8.48 | 8.81 | 85.1 |
| `apex-14g-ck` | 9.40 | 9.12 | 8.10 | 8.48 | 84.9 |
| `swift-qwen4-12g-ck` | 9.05 | 8.98 | 8.48 | 8.83 | 83.8 |

## Inter-judge agreement

Exact same rank positions on 5/21 questions; mean absolute overall-score difference 4.4 points.

## Per-question pooled scores (GLM / DeepSeek)

| Question | `swift-qwen4-12g-ck` | `ud-14g-ck` | `qwen4-12g-ck` | `apex-14g-ck` |
|---|---:|---:|---:|---:|
| coding-20/01 | 92/94 (r1.5/1) | 90/90 (r3.5/3) | 92/92 (r1.5/2) | 90/89 (r3.5/4) |
| coding-20/05 | 88/72 (r4/4) | 90/88 (r3/3) | 95/93 (r1/2) | 92/95 (r2/1) |
| coding-20/09 | 95/95 (r1/1) | 86/90 (r3/3) | 93/93 (r2/2) | 85/89 (r4/4) |
| coding-20/12 | 88/87 (r4/4) | 89/88 (r3/3) | 94/91 (r1/2) | 90/92 (r2/1) |
| coding-20/15 | 93/89 (r1.5/3) | 93/91 (r1.5/2) | 88/94 (r3/1) | 87/85 (r4/4) |
| coding-20/19 | 91/95 (r2/2) | 90/94 (r3.5/3.5) | 93/96 (r1/1) | 90/94 (r3.5/3.5) |
| testset2/python/01 | 93/92 (r1/1) | 88/82 (r3/4) | 91/87 (r2/3) | 86/88 (r4/2) |
| testset2/python/02 | 64/60 (r3/4) | 85/80 (r2/2) | 93/94 (r1/1) | 58/62 (r4/3) |
| testset2/python/03 | 93/92 (r1/1) | 84/84 (r2.5/2.5) | 85/84 (r2.5/2.5) | 80/72 (r4/4) |
| testset2/python/04 | 90/90 (r2/1) | 91/89 (r1/2) | 0/0 (r4/4) | 88/88 (r3/3) |
| testset2/python/05 | 91/88 (r1.5/3.5) | 88/91 (r4/2) | 91/88 (r1.5/3.5) | 90/92 (r3/1) |
| testset2/python/06 | 90/92 (r3/1) | 80/80 (r4/4) | 93/87 (r1/3) | 91/89 (r2/2) |
| testset2/python/07 | 89/92 (r4/2) | 90/90 (r2.5/3) | 91/95 (r1/1) | 90/88 (r2.5/4) |
| testset2/python/08 | 88/35 (r3.5/4) | 88/88 (r3.5/3) | 94/95 (r1/1.5) | 93/95 (r2/1.5) |
| testset2/python/09 | 80/62 (r2.5/3) | 92/92 (r1/1) | 79/68 (r2.5/2) | 60/38 (r4/4) |
| testset2/python/10 | 45/35 (r4/4) | 93/94 (r2/1) | 92/90 (r2/2) | 90/89 (r2/3) |
| testset2/python/11 | 83/87 (r2/2) | 77/78 (r4/3) | 82/75 (r3/4) | 89/88 (r1/1) |
| testset2/python/12 | 90/90 (r3/1) | 88/86 (r4/2) | 93/66 (r1/4) | 92/74 (r2/3) |
| testset2/python/13 | 93/93 (r1.5/1.5) | 90/88 (r3/3) | 93/93 (r1.5/1.5) | 88/86 (r4/4) |
| testset2/python/14 | 86/84 (r3/3) | 90/68 (r2/4) | 85/94 (r4/1) | 92/89 (r1/2) |
| testset2/python/15 | 88/85 (r3/3) | 93/93 (r1/1) | 91/90 (r2/2) | 85/78 (r4/4) |
