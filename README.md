# inkling-code

Run Pi against Inkling 2 Mini on the 24 GB M5. Give Pi a stable local endpoint
throughout a coding session, independent of GemmaChat and individual terminals.
Only one of the two applications may load a heavy local model at a time.

**Implementation plan · 14 December 2026.** The scripts, plist and Pi snippet are
prototypes. The session controls and shared lock below still need implementation.
Verify the adapted GGUF before starting Splash.

## Starting configuration

| Setting | Initial choice |
|---|---|
| Client | Pi, provider `splash-inkling`, model ID `inkling-pi`, OpenAI chat completions |
| Server | Splash 1.8.1 on `http://127.0.0.1:8090/v1`, one active request |
| Target | `IsValorum/Inkling-2-Mini-pi-adapted-APEX-I-NanoPlus-V2.1` in `~/models/Inkling-pi-adapted-NanoPlus/` |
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
| `inkling start` | Validate the selected files, acquire exclusive use before loading, then start Splash. Wait up to 120 s for readiness. Reuse an existing healthy session with the same configuration. Reject a different configuration or an unrelated listener on 8090. |
| `inkling status` | Report the owner, job state, loaded model, effective context, weight residency and last error without generating tokens or warming the model. |
| `inkling stop` | Refuse a busy stop. Once idle, prevent new work, remove the job, wait for the workers and listener to exit, then release ownership. Stopping an absent job succeeds. |

Use the [LaunchAgent](ml.bulat.splash-inkling.plist) only for the session.
Keep the plist outside login autoload directories. Bootstrap it in `gui/$UID`
on start and use `bootout` on stop. A booted-out job needs another bootstrap.
Set `RunAtLoad=true` and remove `KeepAlive`. The current unconditional
`KeepAlive` implies `RunAtLoad` and would also restart a failed preflight.
Serialize start and stop so simultaneous commands cannot race.

Have launchd start one session supervisor on bootstrap. The supervisor owns the
lock and runs Splash in the foreground. Restart Splash only after an unexpected
exit, with at most two retries in five minutes. Reap old workers before each
retry. Invalid files, ownership conflicts and intentional stops end the attempt
immediately. On timeout or exhausted retries, report the error and clean up
the failed session. Never replay an interrupted tool call automatically.

On stop, forward one SIGTERM to Splash. Allow its shutdown timeout to drain
any request that started during the idle check. Give the supervisor longer than
that timeout to exit. If the supervisor dies, end the session and verify its
workers are gone before starting another. Test Splash 1.8.1's parent watchdog
(`SPLASH_APP_PID` set to the supervisor PID) for this case.

### Sharing memory with GemmaChat

`--max-memory` budgets Metal allocations for one Splash instance. Two independent
launchers can each request 13 GiB. Both must participate in the same protocol.

- Use the same nonblocking, exclusive `flock(2)` in both programs, e.g. on
  `~/Library/Application Support/Inkling/local-model.lock`. Keep the file in
  place. The open descriptor holds the lock. A PID or port check alone races.
- Acquire before loading a model. In GemmaChat, cover the model-server and
  Ollama paths in [OllamaService.swift](../GemmaChat/Sources/OllamaService.swift).
  Leave the UI and Apple backend available. If busy, identify the owner and
  preserve the pending prompt. Never terminate the other application's model.
- Keep ownership during requests, between turns and through Splash restarts.
  GemmaChat releases only after its worker exits or Ollama confirms unload.
  Check for surviving workers and resident Ollama models after abnormal exits
  before admitting another load. Fail safely if ownership cannot be resolved.
- After 10 idle minutes Splash can free weights and the in-memory prefix cache.
  **Keep the lock while the endpoint can reload automatically.** The next Pi
  request pays reload and prefill costs. Use `inkling stop` to hand the Mac back
  to GemmaChat for heavy inference.

Until both launchers cooperate, test with GemmaChat's local models unloaded and
keep them off during the session. Independent third-party runners remain outside
the lock. Check for these before memory tests.

## Implementation order and acceptance checks

1. **Verify artifacts.** Compare the completed GGUF's SHA-256 with the
   publisher's digest. Record the model and draft revisions, file hashes and
   Splash version. A partial GGUF can already pass `test -f`.
2. **Prove the foreground recipe.** In [serve.sh](serve.sh), pass the repository
   ID to `--model` and the exact GGUF to `--model-dir` independently of the
   drafter. Set `--served-model-name inkling-pi --announce-served-name`.
   Fix the malformed zsh drafter test. Require the pinned draft for reproducible
   runs. Omitting `--draft-model` selects the family default, so it cannot serve
   as a no-draft control. See [Splash models](https://github.com/incoai/splash/blob/main/docs/models.md)
   and [server options](https://github.com/incoai/splash/blob/main/docs/server.md).
3. **Test [verify.sh](verify.sh) against success and failure.** Poll `/ready`
   within the startup deadline. Use `/health` for liveness only. Check the
   real model in `/status`, the alias and context length in `/v1/models`,
   and an exact short completion through the alias. Return
   nonzero on any failed assertion. Distinguish readiness from the generation
   test so status checks never reload weights. Read logs for this launch only.
4. **Install Pi and record its version.** Merge the provider from
   [pi/models.json](pi/models.json) into [Pi's configuration](https://docs.pi.dev/latest/configuration),
   normally `~/.pi/agent/models.json`. Preserve existing providers. In a disposable repo,
   have Pi read a file, edit it and run a test. Verify streamed tool arguments,
   results on the next turn, reasoning settings and the final diff. Repeat after
   idle release. Cross the [compaction threshold](https://docs.pi.dev/latest/compaction)
   and verify task continuity. With default settings Pi compacts above 49,137
   context tokens and targets 20,000 recent tokens for retention.
5. **Integrate session control and GemmaChat.** Test simultaneous starts in both
   orders, repeated start/stop, a busy stop, a foreign listener, worker and
   supervisor crashes, repeated boot failures, idle reload, logout and handoff
   in both directions. Require at most one heavy engine, no orphaned worker,
   no restart after stop and no job at next login. Confirm launchd can read the
   model and scripts and write logs under the user's account.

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
