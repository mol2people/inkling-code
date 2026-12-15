# inkling-code

Run Pi against Inkling 2 Mini on the 24 GB M5. Give Pi a stable local endpoint
throughout a coding session, independent of GemmaChat and individual terminals.
Switch between heavy local models manually. GemmaChat requires no changes.

## Python coding results, 14–15 December 2026

Both Inkling 2 Mini variants and Qwen4 passed **20 of 21** questions.
Inkling UD had the shortest median time among the three (104 s).
Swift Qwen4 was fastest overall (86 s) and passed 19 of 21.

| Local model | RAM budget (GiB) | coding-20 /6 | testset2 /15 | Total /21 | Median seconds | Failed IDs | Missing IDs |
|---|---:|---:|---:|---:|---:|---|---|
| [Inkling 2 Mini UD-IQ3_XXS](runs/ud-14g-ck/) | 14 | 6 | 14 | **20** | 104 | 11 | — |
| [Inkling 2 Mini APEX-I NanoPlus](runs/apex-14g-ck/) | 14 | 6 | 14 | **20** | 133 | 09 | — |
| [Qwen4 35B-A3B IQ3_XXS](runs/qwen4-12g-ck/) | 12 | 6 | 14 | **20** | 150 | — | 04 |
| [Swift Qwen4 35B-A3B IQ3_XXS](runs/swift-qwen4-12g-ck/) | 12 | 6 | 13 | **19** | 86 | 08, 10 | — |
| [Qwen3.8 27B UD-IQ3_XXS](runs/qwen38-ud-iq3xxs-15g-ck/) | 15 | 6 | 12 | **18** | 494 | 01 | 09, 14 |
| [Swift 1.5 Qwen3.8 27B NanoPlus](runs/swift-qwen38-nanoplus-17g-ck/) | 16.8 | 6 | 11 | **17** | 406 | 09 | 02, 10, 14 |

[![Correct Python answers by deadline for six models. Open the interactive slider.](analysis/quant-pareto/laptop/deadline-preview.svg)](https://mol2people.github.io/inkling-code/)

[**Adjust the deadline per question**](https://mol2people.github.io/inkling-code/) · [View the underlying results](analysis/quant-pareto/laptop/python-21.csv)

The slider counts correct answers submitted by the selected time. It replays
the saved runs. Setting a shorter limit during generation could change the answers.

**RAM usage.** The coding logs do not establish peak RAM for any model.
The table gives Splash's effective budget. Splash capped Swift Qwen3.8
at 16.8 GiB on this Mac despite the 17 GiB request.
In a [separate memory benchmark](runs/memsweep/quick-14g-20261214.md)
at the same 14 GiB budget, Splash reported **11.57 GiB for Inkling UD**
and **11.31 GiB for Inkling APEX** immediately after generation.
These readings exclude other process memory. The original benchmark
records contain no equivalent readings for the four Qwen variants.

Each local model attempted the same six `coding-20` questions (01, 05, 09,
12, 15, 19) and all 15 `testset2/python` questions with a Python REPL,
checker feedback, up to 10 rounds and a soft 900 s budget per question.
All failed and missing IDs refer to `testset2/python`.

We regraded the 120 saved submissions with the [suite checkers](grade_check.py).
The six missing submissions count as zero passes. Median wall time includes
only submitted answers, so it omits time spent on missing submissions.
Qwen4 passed all 20 answers it submitted. Its [question 04 log](runs/qwen4-12g-ck/testset2/python/04-live.log)
ends with a context window error. With one attempt per model and question,
these scores describe this run only.

The [hosted Qwen3.8 27B run](runs/api-arms-protocol.md) also passed 20/21
(5/6 and 15/15) under a separate protocol. The [blind code review](runs/code-quality-tudai/report.md)
covers the two Inklings and two Qwen4 variants only.

An expanded [blind testset2 review](runs/code-quality-tudai-ts2/report.md)
covers all 15 `testset2/python` questions and all 13 run arms that submitted
answers, with three randomized repetitions each by GLM-5.3 full and
DeepSeek-V4.1-Flash. Complete-arm means cluster at the top (`sonnet55_low`
89.3, `glm53-flash-ck` 88.6, `ud-14g-ck` 87.8, `dsv41-flash-ck` 87.5,
`qwen38-27b-ck` 87.3); `ud-14g-ck` is the strongest complete local arm, while
`qwen4-12g-ck` scores 86.2 on answered-only (14/15 submitted, missing q04).

## First foreground trial on this Mac

The Pi-adapted NanoPlus GGUF passed its SHA-256 check. Pi 1.10.0 runs via
`~/.local/bin/pi` using the `inkling-pi` micromamba environment. Its local
provider in `~/.pi/agent/models.json` points to port 8090. The CLI lists the
model and the launcher passed a dry run. Live inference and tool use are
**verified** (14 December 2026): `./verify.sh` passed all critical checks,
decode ran at ~39 tok/s, and Pi completed the smoke task twice — isolated and
on the merged config — fixing a failing unittest with the intended one-line
change while leaving the tests untouched.

## Managed session controls

`inkling.py` (also on PATH as `~/.local/bin/inkling`) implements the session
lifecycle below: `inkling start`, `inkling status`, `inkling stop`, with the
supervisor entry point for the [LaunchAgent](ml.bulat.splash-inkling.plist).
It pins the apex-pi recipe, verifies the GGUF digest (cached by inode/mtime),
serializes start and stop with a file lock, correlates listener ownership by
PID and instance ID, refuses busy stops, and retries an unexpected exit at
most twice in five minutes after readiness. Runtime state lives under
`~/Library/Application Support/inkling-code/`, logs under
`~/Library/Logs/inkling-code/`.

23 tests in [tests/](tests/) exercise the controller and supervisor against
stub Splash children on a scratch port; they pass with launchd disabled. The
first managed live run on the M5 passed on 14 December 2026: `inkling start`
bootstrapped the job and reached readiness with PID/instance correlation, a
second `start` reused the instance in 50 ms, a SIGKILL of the Splash child
produced a fresh replacement instance within ~6 s, `inkling stop` booted the
job out and freed the port in 1.1 s, and `launchctl print` confirmed the
service was gone. Status during a concurrent completion correctly reported
`scheduler.prefilling=1`. Skipped or pending: the 10-minute idle release
observation (skipped), Pi compaction past 49K tokens (run interactively by
the user; Pi retained the task objective, token counts unrecorded), and the
next-login check that the service stays unloaded (guaranteed by the plist
living outside the autoload directories).

1. Unload GemmaChat's heavy local model first. In this directory run
   `./serve.sh` and wait for Splash to report ready. Leave that terminal open.
2. In another terminal, enter a disposable project and run
   `pi --offline --model splash-inkling/inkling-pi --thinking high`.
   Pi's `--offline` disables startup network checks. It does not sandbox tools.
3. Exit Pi, then press Ctrl+C in the server terminal and wait for Splash to
   exit before loading a heavy model in GemmaChat.

The [implementation plan](IMPLEMENTATION_PLAN.md) covers the remaining tests,
managed session controls and alternative profiles. Those controls, the plist
and `verify.sh` are outside this first trial.

## Agent instructions

Coding agents (Pi, OpenCode) read [AGENTS.md](AGENTS.md) on session start. It
pins the `inkling` micromamba environment (Python 3.12,
`~/micromamba/envs/inkling`) for project code and points at the local endpoint
documentation. The `inkling-pi` env stays reserved for the Pi CLI itself.

## Original discussion

The design for inkling-code began in OpenCode session
`ses_d8fa86a8dffeW50VvhHAZ3Tndz` on 14 December 2026. The full message
history, including tool calls and results, is saved locally at
[`~/Documents/inkling-code/session-2026-12-14.json`](session-2026-12-14.json)
(4.5 MiB). The export used OpenCode's experimental endpoint
`/api/experimental/session/{id}/export`.

## Starting configuration

| Setting | Initial choice |
|---|---|
| Client | Pi, provider `splash-inkling`, model ID `inkling-pi`, OpenAI chat completions |
| Server | Splash 1.8.1 on `http://127.0.0.1:8090/v1`, one active request |
| Target | `IsValorum/Inkling-2-Mini-pi-adapted-APEX-I-NanoPlus-V2.1-GGUF` in `~/models/Inkling-pi-adapted-NanoPlus/` |
| Draft | Local `incoai/Inkling-2-Mini-DFlash2` snapshot pinned in [serve.sh](serve.sh) |
| Memory | `--max-memory 13G`, automatic MoE expert streaming, `--idle-release 10m` |
| Tokens | `--max-context 65521`, Pi `contextWindow: 65521`, `maxTokens: 16384` |
| Serving | `--language-only --offline --no-webui --max-cache-disk 0` |

The [GemmaChat 64K measurements](../GemmaChat/ENGINEERING.md#inkling-64k)
support this starting point. Each row is **one run on unadapted weights** with
a 58,500-token prompt and 700 generated tokens on this Mac.

| Target | Metal budget | Peak footprint | Experts in RAM | Decode after long prompt |
|---|---:|---:|---:|---:|
| APEX NanoPlus | 13 GiB | 12.6 GiB | 81% | 41.2 tok/s |
| UD-IQ3_XXS | 14 GiB | 13.7 GiB | 83% | 39.3 tok/s |

Swap did not grow in those runs. GemmaChat reports about 1.1 GB of int8 KV
cache at 64K. Recheck footprint and latency with the adapted weights and real
tool histories. The small speed difference does not establish a winner.

## Session lifecycle

A session lasts from explicit start to explicit stop or logout. Closing Pi or a
terminal leaves the endpoint available to other clients. No server starts at login.

| Proposed control | Behaviour |
|---|---|
| `inkling start` | Reuse a healthy coding session with the same configuration. Reject a different configuration or an unrelated listener on 8090. Otherwise validate the files, start Splash and wait up to 120 s for readiness. `--model apex-pi\|ud-pi` selects the recipe profile (see below); an explicit `--model` that differs from the running session is rejected with a request to stop first. |
| `inkling status` | Report job state, loaded model, effective context, weight residency and last error without generating tokens or warming the model. |
| `inkling stop` | Refuse a busy stop. Once idle, prevent new work, remove the coding job and wait for its workers and listener to exit. Stopping an absent job succeeds. |

Use the [LaunchAgent](ml.bulat.splash-inkling.plist) only for the session.
Keep the plist outside login autoload directories. Bootstrap it in `gui/$UID`
on start and use `bootout` on stop. A booted-out job needs another bootstrap.
Set `RunAtLoad=true` and remove `KeepAlive`. The current unconditional
`KeepAlive` implies `RunAtLoad` and would also restart a failed preflight.
Serialize start and stop so simultaneous commands cannot race.

Have launchd start one session supervisor on bootstrap. It runs Splash
in the foreground. Restart Splash only after an unexpected
exit, with at most two retries in five minutes. Reap old workers before each
retry. Invalid files, port conflicts and intentional stops end the attempt
immediately. On timeout or exhausted retries, report the error and clean up
the failed session. Never replay an interrupted tool call automatically.

On stop, forward one SIGTERM to Splash. Allow its shutdown timeout to drain
any request that started during the idle check. Give the supervisor longer than
that timeout to exit. If the supervisor dies, end the session and verify its
workers are gone before starting another. Test Splash 1.8.1's parent watchdog
(`SPLASH_APP_PID` set to the supervisor PID) for this case.

### Switching between Pi and GemmaChat

The two applications manage their own servers, ports and configurations.
`--max-memory` budgets Metal allocations per Splash instance. Neither application
prevents the other from loading a model, so concurrent loads can exhaust RAM.

- **Before coding**, unload GemmaChat's heavy local model and wait for it to
  exit before running `inkling start`. GemmaChat can stay open on the Apple backend.
- **Before using a heavy model in GemmaChat**, run `inkling stop` and wait for
  it to succeed. After 10 idle minutes Splash can release weights and the
  in-memory prefix cache, but the next Pi request can reload them automatically.

## Implementation order and acceptance checks

Start with the [artifact and launcher checks](IMPLEMENTATION_PLAN.md#1-validate-artifacts-and-launch-the-server).
Then verify the endpoint and complete a [Pi coding task](IMPLEMENTATION_PLAN.md#3-prove-the-pi-tool-loop)
in a disposable repository. Test the [session controls](IMPLEMENTATION_PLAN.md#4-manage-one-coding-session)
with a stub before [acceptance on the M5](IMPLEMENTATION_PLAN.md#5-accept-the-stack-on-the-m5).

## Managed model profiles

Two pi-adapted GGUF profiles are wired into the controller (`inkling.py`).
Both serve the same `inkling-pi` alias on port 8090 at a 14 GiB memory
budget; only the weights differ.

| Profile | Model id | File | Size | SHA-256 (prefix) |
|---|---|---|---|---|
| `apex-pi` (default) | `IsValorum/Inkling-2-Mini-pi-adapted-APEX-I-NanoPlus-V2.1-GGUF` | `~/models/Inkling-pi-adapted-NanoPlus/…V2.1.gguf` | 10,981,551,616 | `e77592c4…` |
| `ud-pi` | `metazero/Inkling-2-Mini-pi-adapted-GGUF` | `~/models/Inkling-pi-adapted-UD/…UD-IQ3_XXS.gguf` | 11,707,400,128 | `b33d0c02…` |

The selection is recorded in session state before the LaunchAgent is
bootstrapped (launchd cannot pass the environment through), so the
supervisor validates and serves exactly the profile `start` recorded.
Switching profiles requires `inkling stop` first; `start --model` refuses
a running session of the other profile. Each profile's digest is verified
on start and cached per profile in Application Support. 14 GiB is the
residency floor for `ud-pi` (weights + KV cache + draft model); check
`experts_resident == experts_total` in `inkling status` to confirm no
expert streaming.

## Benchmark tooling

`bench.py` runs benchmark suites against the endpoint: one isolated
request per question (single-shot) or, with `--agentic ROUNDS`, a tool
loop where the model tests its own work via bash and finishes with an
explicit `submit`. `--repl` replaces bash with a stateful Python/R
interpreter for questions in those languages. Every tool call streams to
`<id>-live.log` while a question runs. Explicit submissions include the
transcript in the answer file.

`runboth.py` screens both managed profiles over the Python questions of
both suites (`coding-20` ids 1,5,9,12,15,19 and `testset2/python`, 21
questions each): stop, start profile, run, repeat, stop. Profiles land in
`runs/apex-14g/` and `runs/ud-14g/`. It is resumable; grading is manual
via the per-suite `private/` checkers with the project interpreter.

### Qwen screen with checker feedback

After the Inkling screen finishes, unload any heavy GemmaChat model. Preview
the commands or run one model from this directory.

```sh
micromamba run -n inkling python runqwen.py --dry-run
micromamba run -n inkling python runqwen.py --model qwen4
```

Omit `--model` to run `qwen4`, `swift-qwen4`, `swift-qwen38` (NanoPlus) and
`qwen38` (unsloth dense, UD-IQ3_XXS) sequentially. Each gets the same 21
Python questions, 10 rounds per question, a 900 s budget, and the REPL, check
and submit tools. Sampling and reasoning follow the same request defaults as
`runboth.py --check-tool`. The models' default reasoning levels may differ.
Memory budgets: qwen4/swift-qwen4 12G (65,536 ctx), swift-qwen38 17G
(65,521), qwen38 15G (splash caps context at 57,329 — it needs 14.3 GB with
reserves and OOMs at 12G; 57k is ample for these questions).

`runqwen.py` starts its own offline Splash server on loopback port 8091.
The benchmark, REPL and checkers use the launcher's Python interpreter
(`inkling` with NumPy 2.5.5 above). Rerunning skips existing answer files
under `runs/qwen4-12g-ck/`, `runs/swift-qwen4-12g-ck/`,
`runs/swift-qwen38-nanoplus-17g-ck/` and `runs/qwen38-ud-iq3xxs-15g-ck/`.
Grade final submissions separately.

### Time budget and fallback grading (14 December 2026 audit)

**The 900 s budget is soft.** `bench.py` checks `--question-budget` at the
start of each round. Generation and tool calls already in progress can
finish after the deadline. Use the answer header's `wall` value for elapsed
seconds.

**A saved answer can remain ungraded.** If the loop ends without a valid
`submit`, `bench.py` saves the last fenced code block from the final
assistant message, if present. It marks the header `fallback=last-block`
and writes `<!-- answer (fallback: no submit call) -->` before the code.
Resume skips this file. `grade_check.py` only recognizes `<!-- answer -->`,
so it reports `NO ANSWER MARKER` and skips the checker for that question.
Record such cases as ungraded until the saved code is checked separately.
No new inference is needed. If the message has no fenced block, the runner
reports failure and writes no answer file.

All 120 saved local answers in the December comparison used the explicit
submission marker.

### Agentic instrument stack (14 December 2026)

All agentic rows run with, in force from their first tool call:

- **Countdown suffix** — every tool result ends with
  `[system: N of ROUNDS assistant turns left; X of BUDGET s budget used]`.
- **Staged budget nudges** — a user-role message once when 50% of either
  budget is spent ("wrap up testing") and once when 20% remains ("make
  submit happen this round"). Only the limits that actually crossed the
  stage threshold are reported.
- **Reasoning logging** — the model's per-round thinking (up to 4000
  chars) is logged to the live log and the answer transcript.
- **Environment** — `.micromamba/env` includes `mpmath` 1.4.1 (installed
  13:23, 14 Dec 2026, at the apex→UD model swap of the first instrumented
  screen; apex rows of that screen ran without it).
- **Prompts** — the multi-language boilerplate was removed from the
  Python prompts of the screen (see `benchmarks/README.md`).

### Check-tool protocol (`--check-tool`)

Experimental, separately labeled: `bench.py --check-tool` (or
`runboth.py --check-tool`, profile tags gain `-ck`) exposes an extra
`check` tool. The model submits complete current solution code; the tool
runs the suite's real checker in a fresh sandbox and returns exactly
`PASS` or `FAIL` — no expected values, no diffs, no tracebacks. Sandbox
contents: `check.py` (for coding-20, with the module-level reference test
loop stripped) and the submission itself; reference solutions are never
copied.

Estimand: solve-and-iterate against a blind grader, i.e. recovery from
spec ambiguity and interface mismatch, not just one-shot solving. Known
limitations, recorded here for honesty:

- The model executes Python on this machine and could in principle
  locate and read the check sandbox or `private/` sources. The prompt
  does not reveal the path; transcripts are auditable for attempts.
- Checker source contains inline reference computations; anyone (or any
  model) with file access has the answer key. Same trust model as the
  grading protocol itself: bench and checkers are trusted, the model is
  not.
- Check calls are unlimited within the existing 10-round / 900 s budget
  and counted in the answer header (`checks=N`, `check_tool=yes`).

The project interpreter is the repository-local micromamba environment
`.micromamba/env` (Python 3.12, NumPy 2.5): `bench.py`'s shebang, the
REPL worker, the model's bash-tool `python3` (PATH) and the grading
checkers all resolve to it, so verification and grading share one
environment.

## Optional manual model comparison

Pi-adapted APEX NanoPlus remains the managed default. For the
[Pi LoRA experiment](IMPLEMENTATION_PLAN.md#ud-and-the-pi-lora), run bare UD
and UD with the adapter under the same llama.cpp build. Splash 1.8.1 excludes
Inkling 2 layers from runtime LoRA updates. The proposed foreground profiles
share the Pi endpoint and run one at a time.

| Proposed invocation | Engine | Purpose |
|---|---|---|
| `./serve.sh --profile apex-pi` | Splash | Pre-adapted NanoPlus at 13 GiB Metal budget |
| `./serve.sh --profile ud` | llama-server | UD-IQ3_XXS control |
| `./serve.sh --profile ud-pi` | llama-server | Same UD file with the official F16 GGUF LoRA |

Stop the managed session first. For each profile, use `./verify.sh --profile NAME`
before sending tasks. Stop the foreground process before switching profiles.
To revert to the managed default, free port 8090 and run `inkling start`.

For a quick manual screen, choose the same two or three [coding questions](benchmarks/README.md)
and one Pi edit-and-test task. Keep prompts, tools, sampling, reasoning effort
(`high`), context and time limits fixed. Record correctness, elapsed time,
output tokens, tool calls, peak memory and swap growth. Inspect standalone
answers separately from tool use.

Repeat discordant tasks before promoting a profile. A small screen can expose
compatibility problems. It cannot establish a general quality gain or attribute
a regression to quantization noise. APEX versus UD also changes the engine.
The original unadapted APEX build remains a separate baseline for NanoPlus.
