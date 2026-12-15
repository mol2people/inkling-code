# Choosing a local model for scientific Python

**Use Inkling 2 Mini Pi-adapted UD-IQ3_XXS with a 14 GiB budget, a Python REPL and checker feedback.** Keep stock Qwen4 as a second opinion.

Inkling UD, Inkling APEX and Qwen4 each passed 20 of 21 problems. UD had the shortest median submission time of the three and the highest mean blind review score across all 21 problems. Its only checker failure exceeded a memory limit while returning numerically correct values.

| Local model | Passed | Median time | Blind quality /100 | RAM budget |
|---|---:|---:|---:|---:|
| **Inkling UD** | **20/21** | 104 s | **87.6** | 14 GiB |
| Inkling APEX | 20/21 | 133 s | 84.9 | 14 GiB |
| Qwen4 | 20/21 | 150 s | 85.1 | 12 GiB |
| Swift Qwen4 | 19/21 | **86 s** | 83.8 | 12 GiB |
| Qwen3.8 | 18/21 | 494 s | — | 15 GiB |
| Swift Qwen3.8 | 17/21 | 406 s | — | 16.8 GiB |

Median wall time includes submitted answers only. Missing submissions count as zero in the pass totals and blind quality means. The four-model blind review excluded both Qwen3.8 variants. RAM budgets are Splash limits. The coding logs do not establish peak RAM usage.

## Why the failures matter

- **Inkling UD** returned correct REML values but allocated 98.5 MB against a 60 MB limit at 6,000 observations. Check memory scaling before applying its code to large cohorts.
- **Inkling APEX** discarded the requested Kalman smoother output and used dense Gaussian conditioning. Numerical cancellation pushed the relative error above tolerance.
- **Qwen4** passed all 20 submitted answers. A context overflow prevented one submission. It had the highest answered-only quality score (89.3/100) and better documentation than UD.
- **Swift Qwen4** returned adjusted p-values in the wrong order for unsorted inputs and incorrect output dimensions for the block bootstrap. The first error can silently assign significance to the wrong hypotheses.
- **Both Qwen3.8 variants** took considerably longer and passed fewer problems than UD.

## Suggested workflow

| Task | Model |
|---|---|
| Statistical methods, numerical algorithms and time-series analysis | Inkling UD |
| General scientific Python and exploratory notebooks | Inkling UD |
| Independent code review and alternative implementations | Qwen4 |
| Documentation and readability improvements | Qwen4 |

The recommendation is based on one attempt per model and question with checker feedback. The small sample and one-question differences limit how confidently these results generalize to other workloads.

## Blind review details

UD had the fewest major flags across the two judges. Qwen4 ranked first most often on GLM’s assessment and had the best mean rank and highest coding-20 score. The judges disagreed on several numerical edge cases. The [blind quality assessment](runs/code-quality-tudai/report.md) documents which concerns were reproduced.

| Run | Pooled mean /100 | Answered only /100 | Mean rank | coding-20 / testset2 | Unique firsts G/D | Major flags G/D |
|---|---:|---:|---:|---:|---:|---:|
| `ud-14g-ck` | 87.6 | 87.6 (n=21) | 2.67 | 89.9 / 86.7 | 3 / 3 | 0 / 1 |
| `qwen4-12g-ck` | 85.1 | 89.3 (n=20) | 2.04 | 92.8 / 82.0 | 8 / 5 | 0 / 3 (+1 missing) |
| `apex-14g-ck` | 84.9 | 84.9 (n=21) | 2.87 | 89.8 / 82.9 | 2 / 4 | 2 / 4 |
| `swift-qwen4-12g-ck` | 83.8 | 83.8 (n=21) | 2.43 | 89.9 / 81.3 | 3 / 7 | 2 / 5 |

G/D gives counts for GLM-5.3 and DeepSeek-V4.1-Flash, respectively. Mean rank uses tied ranks, with 1 best.

[Benchmark results](README.md#python-coding-results-1415-december-2026) · [Blind quality assessment](runs/code-quality-tudai/report.md) · [Failure analysis](runs/scorecard-14g.md)
