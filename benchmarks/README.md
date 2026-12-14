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

The prompt boilerplate "Use Python 3 with NumPy, base R, C11 or Go standard
library as indicated. Go submissions use package bench." was shortened to
"Use Python 3 with NumPy." on 14 December 2026 — in all `testset2/python`
records and the six Python coding-20 records used by the screen (ids
1, 5, 9, 12, 15, 19). The multi-language wording remains in the remaining
coding-20 records and in the original backup, where it is still needed to
select each question's language. Rows already run used the old boilerplate.

On 14 December 2026 five prompt wording fixes from the question-quality audit
([runs/question-quality-assessment.md](../runs/question-quality-assessment.md))
were applied to remove ambiguities that the checkers had silently resolved; no
checker, solution or pilot file changed, so graded rows stay comparable. In
`testset2/python`: q01 now states that each cell's draw block is scattered
into that cell's own columns (the output layout was previously unspecified);
q03 now states the full return signature `(diff, lo, hi, nb)` (`diff` was
previously omitted from the return sentence); q06 now says observations whose
sex is not exactly 0 or 1 are dropped (previously readable as an input
precondition); q14 now requires freqs only monotone, either direction (the
checker's first case uses decreasing `freqs = 1/periods` while the prompt
promised increasing). In `coding-20`: q01 now demands a tuple of three
integer ages on the given day and drops the undefined "window start" wording
(the checker compares against a tuple). Each fix is applied to `prompts.jsonl`
and `questions.md` alike.

Rows graded before the fixes used the older wording: every `apex-14g` row, the
whole `ud-14g` coding-20 leg, and the existing `ud-14g` testset2 answers
(01-05, which include fixed questions q01 and q03 on their old wording). The
pending `ud-14g` testset2 questions (06-15, including fixed q06 and q14) and
any check-tool run use the fixed prompts. Also on 14 December 2026,
`coding-20/private/README.md` was added, noting that `pilot/` holds archived
model attempts rather than an answer key.

