# What to expect from the models on this M5

[Interactive report](index.html) · Updated 15 December 2026 · [Seven-page PDF](laptop.pdf) from 14 December 2026

The [21-question Python comparison](index.html#python) includes checker feedback. Inkling UD, Inkling APEX and Qwen4 each passed 20 questions. Swift Qwen4 passed 19 with the shortest median submission time (86 s).

## Earlier GemmaChat runs

**Use stock Qwen4 when you are waiting for an answer. Give Inkling UD more time for difficult numerical code.** At 60 seconds, 13 of Qwen4’s 20 programs and 3 of Inkling UD’s had finished correctly. At 240 seconds both had delivered 14. With the full 600 s limit, Inkling UD won 18 to 15. Qwen4 solved Q9 and Q20 alone. Inkling solved Q11, Q12 and Q16–18 alone, including the state-space calculation on Q18. This is a practical choice from one small screen. It does not establish a general ranking.

[Local Pareto fronts](mac_frontiers.png) · [Deadline curves](deadlines.png) · [Before and after](before_after.png) · [Size frontiers](size_frontiers.png) · [Historical comparisons](historical.png) · [Tool estimates](agents.png)

## What ran on the laptop

The [archived per-item data](local.csv) cover one response per model and question in each selected run. The two main variables are elapsed seconds and whether the answer passed. The Pareto steps retain a model only if it improves the score over every faster option. Ties in score favor lower median time. The deadline curves instead count all correct answers finished by a given second. A fixed per-item deadline and a median wait answer different questions.

| GemmaChat configuration | Code, n=20 | Median s | Peak GB | Papers, n=15 | Median s | Peak GB |
|---|---:|---:|---:|---:|---:|---:|
| Qwen4 35B GSQ-RCO IQ3_XXS, High | 15 | 44 | 12.7 | 13 | 43 | 12.7 |
| Swift Qwen4 GSQ-RCO IQ3_XXS, Extra high | 12 | 57 | 12.8 | 12 | 67 | 12.7 |
| Inkling 2 Mini UD-IQ3_XXS, High | 18 | 138 | 12.8 | 14 | 98 | 12.8 |
| Inkling 2 Mini APEX NanoPlus V2.1, High | 13/15 attempted | 134 | 13.8 | 13 | 69 | 13.8 |

- The [code archive](../../../../GemmaChat/docs/coding-2026-12-13/README.md) contains wearable-data problems in Python, R, C and Go. Models could not execute code. The underlying timing files in `~/models/coding-run/` have modification times on 13 December from 08:18 to 10:08 CET, within the reported session. Inkling Q6 took 60.118 s. Using rounded seconds would incorrectly count it at 60 s.
- The [APEX archive](../../../../GemmaChat/docs/inkling-apex-2026-12-14/README.md) ended after Q15. Its summary disagrees with the individual data. On Q1–15 the archived UD file records a Q9 failure, giving 14/15. APEX missed Q10 and Q15 and had a 133.9 s median in its JSONL. The summary gives UD 15/15 and APEX 176 s. All figures use the individual records. On the same subset Qwen4 passed 13 and Swift passed 11. The subset omits five hard problems.
- The [paper archive](../../../../GemmaChat/docs/paper-eval-2026-12-12/README.md) uses five papers, 15 questions, PDF tools and a 300 s timeout. For repeated models the report selects the 13 December Splash 1.8.1 runs, plus APEX on 14 December. The selected JSONL modification dates agree with those dates. Earlier Qwen4 runs scored 12 and 14. One question changes a model’s score by 6.7 points. Grading was unblinded and hardware load varied, particularly for Bonsai. Peaks are sampled server footprints in decimal GB.
- **Python with checker feedback, 14–15 December.** [Per-question outcomes](python-21.csv) use the [six local runs](../../../README.md) and their saved checker results. Times come from the answer headers. A missing submission has a blank time and scores zero. The dashboard includes this comparison separately from the GemmaChat figures. RAM budgets apply to Splash. The [Inkling allocations](../../../runs/memsweep/quick-14g-20261214.md) come from a separate workload.

## What compression changed

[Paired source values](paired.csv) · [Derived scores](estimates.csv). All changes are percentage points. The comparison uses task results directly. An earlier plot outside this directory multiplied accuracy by next-token agreement. That calculation has no calibration to solve rates and is excluded here.

1. **Stock Qwen4.** [ISTA-DASLab](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF#results) tested the installed GSQ-RCO IQ3_XXS recipe with the BF16 n-gram table. Its five published differences span −1.18 to +1.10. AIME 2025 used ten runs, GPQA and LiveCodeBench three, and Terminal-Bench 2.1 (89 tasks) and DeepSWE 1.1 (113) one seed. Each apparent agent improvement amounts to roughly one solve. The tests used extra high effort. [Ora](https://huggingface.co/oracomputing/Qwen4-35B-A3B-Ora-GGUF#benchmarks) separately reports 56.5 → 49.2 on multi-turn function calling. The implementations differ. Do not average the two studies.
2. **Inkling UD, unadapted.** [GeekByte](https://geekbyte.com/post/inkling-2-mini-low-bit-gguf-accuracy/#accuracy) compared UD-Q8_K_XL with UD-IQ3_XXS on a different Mac using llama.cpp. First session, five samples per file of 12 HumanEval and 18 GSM8K tasks each. The HumanEval ratio was 0.963 (reported 95% interval 0.874–1.065), then 0.981 in a second session. This is weak evidence for the magnitude or even the sign of a loss.
3. **Stock Qwen3.8 27B UD-IQ3_XXS.** Linearly interpolate the [ISTA UD results](https://huggingface.co/ISTA-DASLab/Qwen3.8-27B-GSQ-RCO-GGUF#results) between UD-Q2_K_XL (9.8 GB) and UD-IQ3_S (12.0 GB) at 10.935 GB. The weight on the larger file is 0.516. For LiveCodeBench, 82.28 + 0.516 × (84.00 − 82.28) gives about 83.2. The parent scored 85.71.
4. **Inkling APEX.** Use the [Inkling GSQ-RCO table](https://huggingface.co/ISTA-DASLab/Inkling-2-Mini-GSQ-RCO-GGUF#results) at 10.982 GB, between 10.61 and 11.43 GB. This assumes similar fidelity at the same file size across quantizers and is the weaker estimate. The released Inkling reference already uses NVFP4/MXFP8. Its 79.62 LiveCodeBench result becomes about 78.4. The adjacent GSQ scores bound the interpolation only. APEX can fall outside them.

A useful check on precision comes from [Prism](https://huggingface.co/prism-ml/Ternary-Bonsai-2.5-27B-GGUF#benchmarks). Qwen3.8 GSQ IQ3_XXS scored 87.6 → 78.6 on LiveCodeBench v6 there, versus 85.71 → 84.57 at ISTA. Transferring the larger loss to the same 85.71 reference would give 76.7. That would move Qwen3.8 below the Inkling estimate. Differences of a point or two are poor grounds for ranking these builds.

The file-size frontier compares measured point scores at each main GGUF size. A Qwen4 installation needs 15.54 GB of main weights plus 40.96 GB of shared BF16 n-grams, or 56.50 GB before its drafter. Counting the table moves both Qwen4 variants far to the right. It is shared on disk and streamed, so the Mac memory chart uses measured footprint instead. Swift and Pi variants have different weights. They are excluded from the parent-only file comparison.

## How far back do these scores take us?

[Release timeline](timeline.png) · [Dated table with linked scores](historical.pdf) · [Machine-readable matches](matches.csv) · [Source index](sources.csv)

The window runs from 14 December 2023 to 14 December 2026. The first comparable point in this selection is 4 March 2024. The comparison uses 30 releases. The steps show the best observed score among these releases up to each date. They are retrospective. A score reported later can place a model on the curve at its release date. No points are imputed before the first or after the last result.

| Local build | Science, GPQA Diamond | Standalone code, LiveCodeBench v6 | Terminal-Bench 2.1 |
|---|---|---|---|
| Inkling Mini APEX | ≈86.0, near GPT-5 High (85.7, 7 Aug 2025) | ≈78.4, between GPT-OSS 20B and 120B (74.6 and 82.7, 5 Aug 2025) | No matched Terminus 2 measurement |
| Qwen3.8 UD | ≈88.4, near GPT-5 Pro (88.4, 7 Aug 2025) | ≈83.2, near GPT-OSS 120B (82.7, 5 Aug 2025) | No matched Terminus 2 measurement |
| Qwen4 IQ3_XXS | 87.5, near Grok 4 (87.5, 9 Jul 2025) | 71.2, near o4-mini (71.8, 16 Apr 2025) | 62.9, near Opus 4.6 (63.8, 5 Feb 2026) |

**Two ways to read a date.** The first release scoring at least as high as the laptop on GPQA was Gemini 2.5 Pro stable for Inkling, Grok 4 for Qwen4, and GPT-5 Pro for Qwen3.8 in this selection. The nearest score can come later. For Terminal-Bench, Gemini 3 Pro (18 Nov 2025) scored 73.9 on a later retest. Opus 4.6 (5 Feb 2026) is much closer to Qwen4's 62.9. A near match is a numerical comparison, not a claim of equivalence.

The first crossing uses scores rounded to one decimal. Nearest matches minimize absolute difference before rounding. Same-day releases share a date. The step line uses the best score that day. These dates are sensitive to missing models, sampling error and the choice of reference protocol. The 86.4 and 87.5 entries use the GPQA figures in Qwen and Moonshot comparison tables, which label the rows GPQA without explicitly specifying the split. Treat those two placements as provisional. Without those rows, the first selected GPQA score above either 86.0 or 87.5 is GPT-5 Pro on 7 August 2025.

**Benchmark drift.** [Terminal-Bench 2.1](https://www.tbench.ai/news/terminal-bench-2-1) was published 6 May 2026 and changed 28 of 89 tasks. The same agent and model could gain 12.1 points or lose 0.9. There is no single defensible offset. The table uses 2.1 scores from the current leaderboard where available and the published retest for additional pairs. For Gemini 3.1 Pro the two sources report 65.6 and 70.7 respectively. The [LiveCodeBench leaderboard](https://livecodebench.github.io/leaderboard) defaults to a wider window than the [175-item v6 evaluation](https://github.com/IST-DASLab/GSQ-RCO-eval). The table favors named v6 reports, including Qwen’s February–May 2025 slice. Some reports do not specify exact item IDs, so comparability remains approximate.

Dates follow public launches, identified snapshots or stable releases. References include [Claude 3](https://www.anthropic.com/news/claude-3-family), [GPT-4o](https://openai.com/index/hello-gpt-4o/), [Claude 3.5 Sonnet](https://www.anthropic.com/news/claude-3-5-sonnet), [o1-preview](https://developers.openai.com/api/docs/models/o1-preview), [o3 and o4-mini](https://openai.com/index/introducing-o3-and-o4-mini/), [Claude 4](https://www.anthropic.com/news/claude-4), [Gemini 2.5 stable](https://blog.google/products-and-platforms/products/gemini/gemini-2-5-model-family-expands/), [Grok 4](https://x.ai/news/grok-4), [GPT-OSS](https://openai.com/index/gpt-oss-model-card/), [GPT-5](https://openai.com/index/introducing-gpt-5/), [Sonnet 4.5](https://www.anthropic.com/news/claude-sonnet-4-5), [GPT-5.1](https://openai.com/index/gpt-5-1/), [Opus 4.5](https://www.anthropic.com/news/claude-opus-4-5), [Google model cards](https://deepmind.google/models/model-cards/), [Opus 4.6](https://www.anthropic.com/news/claude-opus-4-6), [GPT-5.3-Codex](https://openai.com/index/introducing-gpt-5-3-codex/), [GPT-5.4](https://openai.com/index/introducing-gpt-5-4/), [OpenAI model release notes](https://help.openai.com/en/articles/9624314-model-release-notes) and [Terminal-Bench’s release column](https://www.tbench.ai/?version=2.1). Each populated benchmark cell in history.csv has a source ID in sources.csv.

## Historical and tool comparisons

[Historical scores](history.csv) retain LiveCodeBench v6, GPQA Diamond and Terminal-Bench 2.1 as separate scales. No AA v4/v5 conversion was necessary. Matched names and editions still allow different reasoning budgets, sampling and runtimes. Older public questions may also have been seen during training. A similar score on one axis does not imply similar general ability.

- [MiMo’s comparison](https://huggingface.co/XiaomiMiMo/MiMo-V2-Flash) gives Sonnet 4.5, GPT-5 High and Gemini 3 Pro. [OpenAI](https://openai.com/index/introducing-gpt-5-for-developers/) also reports GPT-5 High GPQA. [Qwen’s smaller model table](https://huggingface.co/Qwen/Qwen3.5-4B/blob/851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a/README.md) supplies GPT-OSS. [Qwen’s larger table](https://huggingface.co/Qwen/Qwen3.5-397B-A17B-FP8/blob/0cbad850b99e46399f2b600e120e69ebe3dcb499/README.md) and [Anthropic](https://www-cdn.anthropic.com/bf10f64990cfda0ba858290be7b8cc6317685f47.pdf#page=19) supply Opus 4.5.
- [Terminal-Bench 2.1](https://www.tbench.ai/?version=2.1) uses Terminus 2 rows only for the historical chart. Selected published results include Gemini 3.1 Pro High 65.6 ± 3.2 and Opus 4.7 Max 66.1 ± 2.7. The single-seed Qwen4 result is 62.9. The leaderboard and quant study have different replication.
- [Agent scenarios](agent_scenarios.csv) start from [these baselines](agents.csv). [Thinking Machines](https://thinkingmachines.ai/model-card/inkling-2-mini/) used Pi for Inkling Terminal-Bench. [Harness Hub](https://huggingface.co/harness-hub/Inkling-2-Mini-pi-adapted#results) separately measured a Pi adapter benefit of 44.2 → 56.9 at 1 h and 58.1 → 61.0 at 4 h, 89 tasks, three trials, 131k context. The estimated 55 and 59 start from the adapted results. Neither is a prediction for the local 900 s, 10-round screen.
- For unmeasured tool scores the planning assumption is halfway between no loss and the losses of 4.5 points on Terminal-Bench and 3.1 on DeepSWE reported by Prism for Qwen3.8 GSQ IQ3_XXS. The midpoint makes no claim to statistical optimality. The estimates deliberately give APEX and UD the same penalty. There is too little evidence to resolve the gap. These scenarios omit uncertainty about adapters, decoding, time limits and runtime. DeepSWE version equivalence across vendors is unverified.
- [Swift Qwen4](https://huggingface.co/ukisai/Swift-Qwen4-35B-A3B) and [Swift 1.5 Qwen3.8](https://huggingface.co/ukisai/Swift-1.5-Qwen3.8-27B-GGUF) use their own BF16 baselines. Swift Qwen4’s publisher reports approximately 77.12 on Terminal-Bench compared with 70.11 for stock under its protocol. ISTA's stock baseline is 61.8. This 8.3-point shift is larger than most estimated quant effects. Swift 1.5 NanoPlus also has an uncensored weight modification. The 14.16 GB MiniPlus file is omitted because it failed the recorded 64K launch. No dedicated Swift solve-rate measurement was found for either installed Swift build on these public tests.

## Rebuild

Run `micromamba run -n inkling python build.py` from this directory. The script uses the included CSV snapshots and Matplotlib. The HTML embeds all data and figures and works offline. Optional `--refresh` rebuilds local.csv from the sibling GemmaChat archive and the original coding timings under `~/models/coding-run/`. No model endpoint is used.
