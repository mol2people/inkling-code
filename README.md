# inkling-code

Stable local coding stack: **pi (harness) + Inkling 2 Mini + Splash (server)** on the 24 GB M5.

The GemmaChat app keeps serving chat; this project adds an app-independent serving
path so pi can rely on a fixed endpoint that survives crashes and app restarts.

## Architecture

```
pi (CLI harness) ──HTTP──▶ splash serve (fixed port 8090, launchd-managed)
                              ├── Inkling GGUF (pi-adapted NanoPlus; pending bake-off)
                              ├── DFlash2 drafter (Splash pairs it)
                              └── PLE expert streaming under --max-memory
```

Rule: the GemmaChat app and this server never run Inkling at the same time
(two ~12 GB residents do not fit in 24 GB). `--max-memory` makes the second
launch fail instead of swapping.

## Files

| File | Purpose |
|---|---|
| `serve.sh` | Launch Splash with the fixed recipe (args mirror GemmaChat's `.inklingApex` case) |
| `ml.bulat.splash-inkling.plist` | launchd agent: `KeepAlive`, not loaded at boot; `launchctl kickstart` starts, `launchctl bootout` stops |
| `pi/models.json` | Snippet to merge into `~/.pi/models.json` (explicit `contextWindow` 65521 / `maxTokens` 16384 — pi's defaults 128000/16384 are the documented traps) |
| `verify.sh` | One-time boot verification: health, model list, one completion, KV line, tok/s |

## Status (2026-12-14)

- [x] Plan verified against pi docs (models.json schema, llama.cpp integration)
- [ ] pi-adapted NanoPlus download (in flight, sha256 check pending)
- [ ] Coding-20 bake-off APEX vs UD-IQ3_XXS (in flight; picks the base model)
- [ ] pi install
- [ ] Boot verification (esp. the KV-cache line → settles the ±2× memory estimate)
- [ ] Drafter acceptance check on the pi-adapted weights (drop `--draft-model` if poor)

## Model decision tree

1. Default: `IsValorum/Inkling-2-Mini-pi-adapted-APEX-I-NanoPlus-V2.1` (10.23 GiB,
   `~/models/Inkling-pi-adapted-NanoPlus/`).
2. If coding-20 shows the 2-bit middle-block experts hurting: UD-IQ3_XXS
   (`unsloth/Inkling-2-Mini-GGUF:UD-IQ3_XXS`) + official harness-hub pi LoRA
   (53.5 MB, `--lora`).
3. Either way the pi config in `pi/models.json` stays identical (same `id`).

## References

- Measured harness overheads (TestDino 2026-10-08): pi 1.9k / OpenCode 13.4k /
  aider ~2.5k / omp ~18.5k fixed prefix tokens. pi's compaction: trigger at
  window − 16,384, keep 20k recent verbatim.
- Official pi adapter measured (vLLM, 131k ctx, effort high): TB2.1 56.2→70.8%
  pass@3; −22–33% tool calls, −38–40% output tokens. GGUF builds not re-evaluated.
