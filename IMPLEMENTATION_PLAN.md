# Implementation plan for inkling-code

**Target** — On the 24 GB M5, start a local coding session on demand, use Pi
from multiple terminals, then stop the session without leaving a model running.
GemmaChat stays independent. The user switches heavy models manually.

**Status on 14 December 2026** — Proposed work. The repository contains a
foreground launcher, a verification script, a LaunchAgent prototype and a Pi
provider snippet. The commands below describe the intended interface.

## Delivery sequence

| Step | Deliverable | Evidence required before proceeding |
|---|---|---|
| 1 | Foreground recipes for Splash and llama.cpp | Dry tests for all three profiles, then verified GGUFs before loading each profile |
| 2 | HTTP verification | Confirm the selected base, adapter state, context and completion through the alias |
| 3 | Pi integration | Pi fixes a failing test in a disposable repository |
| 4 | Session controls | Lifecycle tests pass against a stub server, then Splash |
| 5 | Daily-use acceptance | Idle recovery, compaction, crash recovery and clean shutdown on this Mac |

Steps 1–3 establish the foreground setup. Steps 4–5 cover managed Splash
sessions with Pi-adapted APEX NanoPlus. The two UD profiles are for
[manual comparison](README.md#optional-manual-model-comparison). Implement
and test their launch and verification paths, but keep the choice of daily
model independent of the comparison. Track live compatibility separately
for each profile. Keep the session export, weights, logs and user settings local.

## 1. Validate artifacts and launch the server

**Files** — [serve.sh](serve.sh), proposed `inkling.py`, `tests/test_recipe.py`.

Use a single Python standard-library module for the recipe, verification and
later session controls. Retain the two existing shell entry points as thin
wrappers. Resolve files relative to the script directory, including when invoked
from another repository. Use an absolute interpreter path in launchd. On this
Mac check `/opt/homebrew/bin/python3` first and record its version.

### Select a foreground profile

Give `./serve.sh` and `./verify.sh` the same `--profile` option. Resolve each
profile to one recipe. Default to `apex-pi` and reject unknown names.

| Profile | Engine | Base GGUF | Runtime adapter |
|---|---|---|---|
| `apex-pi` | Splash | Pi-adapted NanoPlus | None, adaptation already included |
| `ud` | llama-server | Unsloth UD-IQ3_XXS | None |
| `ud-pi` | llama-server | Same UD-IQ3_XXS file | harness-hub Pi F16 GGUF at scale 1 |

[Splash 1.8.1](https://raw.githubusercontent.com/incoai/splash/2589261feaeb32d6b50e64ae95ca90ea1c9f4e4d/docs/models.md)
accepts a PEFT directory via `--lora` but excludes Inkling 2 layers from
LoRA updates. Use llama.cpp for both UD profiles to hold the engine fixed.
Never apply a second adapter to APEX. Only resolve artifacts for the requested
profile, so a missing LoRA cannot block `apex-pi` or `ud`.

### Splash artifacts

The [original discussion](README.md#original-discussion) contains the following
Hugging Face file metadata. These are expected values from the export. Verify
the completed local file separately.

| Item | Expected value |
|---|---|
| Repository | `IsValorum/Inkling-2-Mini-pi-adapted-APEX-I-NanoPlus-V2.1-GGUF` |
| File in `~/models/Inkling-pi-adapted-NanoPlus/` | `Inkling-2-Mini-pi-adapted-APEX-I-NanoPlus-V2.1.gguf` |
| Size | 10,981,551,616 bytes |
| SHA-256 from the Git LFS object ID | `e77592c42e15c682d1a738cb2c50a1a2ff629fa8c7b1ff2e34db1d6f9918fe2b` |
| DFlash2 snapshot | `incoai/Inkling-2-Mini-DFlash2` at `4f9088ea66c21f2b99ed657d1941c306b03e84d2` |

1. Check size before hashing. Stream the digest once and repeat if the path,
   device, inode, size or modification time changes. Reject files that change
   during hashing. Check the draft's `config.json` and `model.safetensors`
   resolve to readable files. Record the digest and Splash version locally.
2. Build an argument list. Pass the repository ID to `--model`, the exact GGUF
   path to `--model-dir`, and the local snapshot to `--draft-model`. Add
   `--served-model-name inkling-pi --announce-served-name`. Preserve the
   [starting configuration](README.md#starting-configuration) and set
   `--max-concurrent-requests 1`. Print the resolved recipe before exec.
3. Keep foreground overrides for testing. A different GGUF must carry its own
   ID and validation metadata. Reject incomplete overrides and missing drafts.
   Omitting the draft flag can select a cached default in [Splash](https://github.com/incoai/splash/blob/main/docs/models.md).

**Check** — Substitute a program that records argv. Test paths with spaces, a
partial file, wrong digest, missing draft and a changed file after verification.
No failure case may execute Splash. Before the live run, unload other heavy
models. Start `./serve.sh` in the foreground and retain this launch's log.

### UD and the Pi LoRA

The cached [Unsloth base](https://huggingface.co/unsloth/Inkling-2-Mini-GGUF)
is `Inkling-2-Mini-UD-IQ3_XXS.gguf` at revision
`8078d149286eec7193795413b9e0643da6d11fa1`. Its GGUF header declares
`inkling2_loop`. Check the 11,663,310,784-byte file against the publisher's
digest before use. Record the resolved file path and digest for both runs.

For `ud-pi`, obtain only [the separate GGUF adapter](https://huggingface.co/harness-hub/Inkling-2-Mini-pi-adapted-GGUF)
from `harness-hub/Inkling-2-Mini-pi-adapted-GGUF`. Pin its revision and
verify the SHA-256 of `Inkling-2-Mini-pi-adapted-lora-F16.gguf` (about 27 MB).
The [53.5 MB PEFT weights](https://huggingface.co/harness-hub/Inkling-2-Mini-pi-adapted/tree/main)
use a different format. Skip the merged Q8_0 model. Acquire artifacts separately
from offline startup. Do not modify the base file.

With `UD_GGUF` and `PI_LORA_GGUF` resolved to verified local files, the
proposed `ud-pi` command for llama-server 1.1.1 (build 12977) is

```sh
/opt/homebrew/bin/llama-server -m "$UD_GGUF" \
  --lora "$PI_LORA_GGUF" \
  --host 127.0.0.1 --port 8090 --alias inkling-pi \
  --ctx-size 65521 --parallel 1 --jinja --reasoning-effort high \
  --offline --no-webui
```

For `ud`, omit exactly the `--lora` argument and its value. Start a fresh
process for each profile. Stop the preceding server and verify port 8090 is
free first. Keep Splash's DFlash2, memory budget and idle-release settings
out of both llama.cpp commands. Measure memory pressure and swap during load
and long prompts. The adapter file size does not predict total memory use.

**Check** — Compare captured argument lists. Reject missing or corrupt adapters
and unexpected combinations. Treat unsupported architecture, tensor mismatch,
load failure or insufficient context as a failed profile. Preserve the error
and stop the process. Never silently retry with bare UD or a smaller window.

## 2. Separate readiness from generation

**Files** — [verify.sh](verify.sh), `inkling.py`, `tests/test_http.py`.

Share one read-only probe between start, status and verification. Status takes
one snapshot. Start polls for up to 120 s after preflight, bounding each call
by the remaining deadline. A verification completion has a separate timeout.

For `apex-pi`, check the following Splash endpoints.

| Probe | Pass condition |
|---|---|
| `GET /health` | HTTP 200 establishes liveness only |
| `GET /ready` | HTTP 200 before the deadline |
| `GET /status` | Fresh response, expected `instance.model`, loopback endpoint and `capabilities.max_context_tokens == 65521` |
| `GET /v1/models` | Alias `inkling-pi` present with the same context length |
| `POST /v1/chat/completions` | Explicit verification only. Request the alias, require a completed reply with trimmed content `ok` and report usage |

For both UD profiles, use the [llama-server API](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md)
instead of Splash's `/ready` and `/status`. Wait for HTTP 200 on `/health`.
Confirm the base path via `/props`, alias via `/v1/models` and one slot with
at least 65,521 tokens via `/slots`. Run the same completion check.

- `GET /lora-adapters` must return an empty list for `ud`. For `ud-pi`, require
  exactly the verified adapter path at scale 1. Check that Pi sends no
  request-level `lora` override. Record the engine version and both file hashes.
- Test incorrect path, zero scale, missing adapter and unexpected adapter on
  the control. A matching alias alone cannot establish which weights ran.

Retry temporary connection failures and startup 503s within the deadline.
Reject wrong identity immediately. Return nonzero on any failed assertion.
Distinguish a wrong answer or truncated generation from a server failure.
Never generate a completion to check status or decide whether to restart.

**Check** — A delayed server that becomes ready within the deadline must pass.
Malformed JSON, unknown model, incorrect context, timeout and empty content must
each make `./verify.sh` exit nonzero. Repeat the success case against Splash.
Record status fields for the idle, generating and released states. Keep prompts
out of status fixtures.

## 3. Prove the Pi tool loop

**Files** — [pi/models.json](pi/models.json), proposed `tests/pi-smoke/` fixture.

Install Pi using its [quickstart](https://docs.pi.dev/latest/quickstart) and
record the version. Start with an isolated [agent directory](https://docs.pi.dev/latest/cli)
using `--agent-dir` and `--no-session`. Place only the provider snippet in
that directory as `models.json`. Select `splash-inkling/inkling-pi`
explicitly and use a disposable Git repository with no credentials or private data.

- Provide a small Python function with a boundary error and a failing
  `unittest` case. Confirm the failure independently before starting Pi.
- Ask Pi to reproduce the failure, fix only the function and rerun the tests.
  Inspect streamed tool arguments, tool results on subsequent turns, effective
  reasoning effort, completion status and the final diff. Rerun tests outside Pi.
- Require the intended file change, unchanged tests, a passing independent run
  and no calls to another provider. If the HTTP test passed but tools failed,
  inspect the streamed request and response before changing compatibility flags.
- Use a backend-neutral display name for the shared alias. After the isolated
  run succeeds, merge only `providers.splash-inkling` into
  the active [Pi configuration](https://docs.pi.dev/latest/configuration).
  Default path is `~/.pi/agent/models.json`. Back up existing settings and
  preserve all other providers. Repeat with the merged config on a fresh copy.
  Stop the foreground server and confirm port 8090 is free before managed startup.

For UD compatibility, repeat the isolated smoke task on a fresh checkout for
each profile at `high` reasoning effort. Record load, adapter verification and
tool execution separately from task correctness. A successful load does not
establish a quality improvement. Leave comparative scoring to the user.

## 4. Manage one coding session

**Files** — `inkling.py`, [LaunchAgent](ml.bulat.splash-inkling.plist),
`tests/test_session.py`, `tests/fake_splash.py`.

Manage only `apex-pi` in this phase. Treat a foreground llama-server on 8090
as an unrelated listener even if its alias matches. Never stop it via launchd.
Expose the executable as `inkling` on the user's PATH. Use one controller with
a private supervisor entry point. Keep runtime state under
`~/Library/Application Support/inkling-code/` and per-launch logs under
`~/Library/Logs/inkling-code/`. Serialize only this project's start and stop
operations with a local file lock. GemmaChat never reads or acquires it.

| Command | Required behaviour |
|---|---|
| `inkling start` | Reuse a healthy matching job. Reject a different recipe or foreign listener. Validate artifacts, bootstrap the job and wait for the probes in step 2. |
| `inkling status` | Show job and process identity, model, context, active work, weight residency, last error and log path. Distinguish stopped, starting, ready, idle-released, recovering and failed. |
| `inkling stop` | Succeed if absent. Decline while busy or if activity cannot be established. Otherwise boot out the managed job and wait for its processes and listener to disappear. |

### Ownership and restart rules

1. Keep the plist outside login autoload directories. Set `RunAtLoad=true`,
   remove `KeepAlive` and use absolute paths. Bootstrap in `gui/$UID` on demand.
   Target only `gui/$UID/ml.bulat.splash-inkling` for removal. Check access to
   the scripts under Documents from launchd in the first managed run.
2. The supervisor starts one foreground child. Record its PID, recipe, launch
   time and Splash `instance.id` atomically. Check `instance.pid` against the
   launched process and correlate it with the managed job before reuse.
   A PID file or a response on port 8090 alone cannot establish ownership.
3. Read `transport.status_stale`, `transport.recovering`, `frontend`, `scheduler`
   and `weights` from the observed Splash 1.8.1 status schema. Treat stale or
   missing activity data as unknown. Include queued work and weight restoration
   in the busy check. Allow Splash's internal engine recovery to finish while
   the server process lives.
4. Restart only an unexpectedly exited server after it reached readiness.
   Allow at most two retries in a rolling five minutes. Reap workers before
   retrying. Apply a fresh readiness deadline to each attempt. A failed initial
   launch, expired deadline or exhausted retries ends the session with a
   diagnostic. Remove any inactive job registration before the next start.
5. On intentional stop, disable retries and forward SIGTERM once. Give launchd
   a longer exit timeout than [Splash's drain interval](https://github.com/incoai/splash/blob/main/docs/server.md).
   Test `SPLASH_APP_PID` with the supervisor PID for parent death. If the
   supervisor dies, verify worker cleanup before a new start. Never signal an
   unrelated listener or replay a tool call. Never report success with a
   surviving managed worker.

**Check** — Run `/opt/homebrew/bin/python3 -m unittest discover -s tests`
with fake HTTP responses and a stub child. Exercise concurrent starts,
repeated stops, stale state, wrong PID, occupied port, a busy stop, startup
timeout, internal recovery and three crashes inside five minutes. Require a
single child, exactly two retries after readiness and no retry after stop.
Use a separate test label and port for launchd integration.

## 5. Accept the stack on the M5

Run one real managed session with the validated weights. Capture the versions,
recipe, failure logs and measurements for each check.

| Exercise | Acceptance criterion |
|---|---|
| Start twice from separate terminals, close the first | Same server instance. The second terminal completes the Pi smoke task. |
| Leave the endpoint idle for 10 minutes | Observe released weights. Status leaves them released. A Pi request restores them and completes. |
| Cross the default [compaction threshold](https://docs.pi.dev/latest/compaction) of 49,137 tokens | Pi compacts, retains the task objective and completes a test-backed follow-up edit. Record actual token counts and settings. |
| Interrupt the managed Splash child during a disposable task | A replacement becomes ready on 8090. The interrupted action is reported and no write is duplicated. |
| Stop, then check the next normal login | Workers exit, the port is free and the service stays unloaded. Verify at the next login without forcing logout. |

Measure time to first token, repeated-prefix reuse, decode rate, peak footprint,
memory pressure and swap delta during a long tool session with Pi-adapted
APEX NanoPlus. Report cold reloads separately. Record any untested case as pending.

**Rollback** — Stop the managed job, verify its workers are gone and restore
only the prior Pi provider entry from the backup. Remove the command link only
if this installation created it. Keep model files and unrelated settings intact.
If only session management fails, the verified foreground launcher remains usable.
