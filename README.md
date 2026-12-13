# inkling-code

Run Pi against Inkling 2 Mini on the 24 GB M5. Give Pi a stable local endpoint
throughout a coding session, independent of GemmaChat and individual terminals.
Switch between heavy local models manually. GemmaChat requires no changes.

**[Implementation plan](IMPLEMENTATION_PLAN.md) · 14 December 2026.** The
scripts, plist and Pi snippet are prototypes. Follow the plan for file changes,
acceptance tests and rollback. The session controls below still need implementation.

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
| `inkling start` | Reuse a healthy coding session with the same configuration. Reject a different configuration or an unrelated listener on 8090. Otherwise validate the files, start Splash and wait up to 120 s for readiness. |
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

Start with the [artifact and launcher checks](IMPLEMENTATION_PLAN.md#1-validate-the-build-and-launch-splash).
Then verify the endpoint and complete a [Pi coding task](IMPLEMENTATION_PLAN.md#3-prove-the-pi-tool-loop)
in a disposable repository. Test the [session controls](IMPLEMENTATION_PLAN.md#4-manage-one-coding-session)
with a stub before [acceptance on the M5](IMPLEMENTATION_PLAN.md#5-accept-the-stack-on-the-m5).
Keep the model comparison separate from deployment.

## Choosing the model

Use [Coding-20](../GemmaChat/coding-20/questions.md) to screen standalone
function generation. Keep the results separate from the Pi evaluation. Neither
a base-model score nor a published adapter result on another engine establishes
which configuration solves repository tasks here.

| Pi candidate | Budget | Purpose |
|---|---:|---|
| Original APEX NanoPlus | 13 GiB | Baseline for the adapted build |
| Pi-adapted APEX NanoPlus | 13 GiB | Initial deployment candidate |
| `unsloth/Inkling-2-Mini-GGUF:UD-IQ3_XXS` + official Pi LoRA | 14 GiB | Alternative if the adapter loads and fits via `--lora DIR` |

Run paired tasks from clean copies of identical commits. Include a failing test,
a multi-file change, a numerical bug, a behaviour-preserving refactor and recovery
after a failed edit. Keep hidden tests, solutions and earlier outputs outside
Pi's workspace. Match tools, reasoning effort, sampling, time and token limits.
Alternate candidate order and record cold starts separately from warm turns.

- **Primary outcome** — tasks passing all hidden checks within budget. Report
  paired wins, losses and ties. Count timeouts and broken tool calls that prevent
  completion as failures.
- **Cost and reliability** — record elapsed time, generated tokens, tool calls
  and invalid calls, time to first token, repeated-prefix reuse, draft acceptance
  where available, peak footprint, memory pressure and change in swap usage.
- **Decision** — exclude unstable configurations. Prefer more tasks solved,
  then lower elapsed time on jointly solved tasks and lower memory use. Repeat
  discordant cases before switching on a small difference. Keep adapted NanoPlus
  if results remain inconclusive and it passes the integration checks.

This compares deployable configurations. The quantization, adapter application
and memory budget differ across the two adapted candidates, so a score difference
cannot isolate the effect of the 2-bit experts.
