# Coding benchmarks

The three suites contain 50 standalone questions. Each `prompts.jsonl` record
has an integer `id` and a `question` string. IDs restart at 1 in each suite.
Identify a result by suite and ID, for example `testset2/kernels/01`.

| Suite | Tasks | Prompts | Grading materials |
|---|---:|---|---|
| [Coding-20](coding-20/questions.md) | 20 | [Python, R, C and Go](coding-20/prompts.jsonl) | [Checks and prior attempts](coding-20/private/) |
| [Testset2 Python](testset2/python/questions.md) | 15 | [Data analysis, ML and statistics](testset2/python/prompts.jsonl) | [Checks and solutions](testset2/python/private/) |
| [Testset2 kernels](testset2/kernels/questions.md) | 15 | [C11 numerical kernels](testset2/kernels/prompts.jsonl) | [Checks and solutions](testset2/kernels/private/) |

For blinded comparisons, give each model only the current question in an
isolated workspace without access to this checkout. The `private/` directories
contain grading code, calibration notes and answers. Each Testset2 checker reads
the adjacent `solutions/` directory. Grade submissions in a disposable copy to
preserve the references.

Copied on 14 December 2026 from `GemmaChat/coding-20` and the OpenCode scratch
directory `testset2`. The original Python prompt backup is retained under
`testset2/python/private/`. Use the current `prompts.jsonl` for comparisons.
