# LoRA / PEFT adapter scouting report — Qwen benchmark families

**Date:** 2026-12-14  
**Scope:** Local benchmark models in `runqwen.py` on Apple Silicon / Splash / llama.cpp:

| Profile | Base / checkpoint | Current local artifact | Runtime LoRA in screen? |
|---|---|---|---|
| `qwen4` | `Qwen/Qwen4-35B-A3B` (`qwen4_moe`, MoE hybrid) | `ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF:IQ3_XXS` | No |
| `swift-qwen4` | `ukisai/Swift-Qwen4-35B-A3B` (full-weight fine-tune of Qwen4) | `ukisai/Swift-Qwen4-35B-A3B-GSQ-RCO-GGUF:IQ3_XXS` | No |
| `swift-qwen38` | `ukisai/Swift-1.5-Qwen3.8-27b` → `ajgazin/...Uncensored-MTP` → IsValorum VAL-APEX-I NanoPlus V3 (full-weight merge/quant) | `IsValorum/Swift-1.5-Qwen3.8-27B-Uncensored-MTP-VAL-APEX-I-NanoPlus-V3-GGUF` | No |
| `qwen38` | `Qwen/Qwen3.8-27B` (`qwen3_5`, dense GDN hybrid) | `unsloth/Qwen3.8-27B-GGUF` UD-IQ3_XXS | No |

`runqwen.py` starts Splash with `inkling.SPLASH_BIN serve` and no `--lora` argument. All four runs therefore use merged or stock GGUFs.

Related Inkling profiles (`apex-pi`, `ud-pi`): both are pre-adapted GGUFs that already have the `harness-hub/Inkling-2-Mini-pi-adapted` Pi LoRA merged/baked into the weights; they are also served without runtime `--lora`. No LoRA adapter files were found under `~/models` or the HF cache during the provenance audit. The separate ~27 MiB F16 Inkling LoRA in `IMPLEMENTATION_PLAN.md` is only a proposed `llama-server --lora` experiment and was not used by these benchmark screens.

## Method and provenance

Read-only research was performed by two models:

- **Worker:** `tudai/Qwen/Qwen3.8-27B` at `high` reasoning effort.
- **Coordinator:** `tudai/zai-org/GLM-5.3` at `max` reasoning effort (the big GLM-5.3 model, not Flash). `tudai` exposes only the `max` variant; the attempted `opencode-go` low-thinking coordinator failed because that API key was expired.

Both agents queried the Hugging Face API, candidate READMEs/cards, adapter configs and file lists, GitHub, Reddit, and the wider web. Findings below are from live queries on 2026-12-14; individual claims from model cards are marked as vendor/author claims unless independently verified. No benchmark processes or local model files were modified.

### Search/verification notes

- Hugging Face API `?other=base_model:adapter:...` does **not** filter; it returned identical trending payloads for four different probes. Use `search=` plus local tag inspection, or the Hub UI URL `huggingface.co/models?other=base_model:adapter:<owner>/<repo>`.
- Inspect `adapter_config.json` — including subfolders such as `peft/` or `*-r32/` — to verify `base_model_name_or_path`, `r`, `lora_alpha`, `target_modules`, and `peft_type`.
- GitHub hosts recipes, evaluators, and training scripts rather than these adapters; adapters are primarily on Hugging Face.
- Qwen4-35B-A3B is recent (released 2026-12-03), so adapter quality evidence is thin outside a few harness/RL lines. Treat self-reported evals as provisional.
- Confirm the exact model generation before use: Qwen4 (`qwen4_moe`/`qwen4_exp`) and Qwen3.8-27B (`qwen3_5`) are not interchangeable, and `Qwen3.8-Flash-Next` is a different MoE base.

## Compatibility rubric and traps

1. **Architecture lock.** Qwen4-35B-A3B is a 40-layer MoE hybrid (`qwen4_moe`/`qwen4_exp`) with attention, Gated DeltaNet (GDN), shared expert, and routed expert tensors. Qwen3.8-27B is a 64-layer dense hybrid (48 GDN + 16 full-attention layers, plus MTP head). Adapters do not transfer between these families or from older Qwen3/Qwen3.5 artifacts.
2. **GDN tensor fusion in GGUF.** PEFT adapters may carry separate GDN input tensors (`in_proj_qkv`, `in_proj_z`, `in_proj_a`, `in_proj_b`), while Unsloth/ISTA-DASLab GGUFs fuse them into tensors such as `attn_qkv_gate`. Naive `convert_lora_to_gguf.py` conversion can fail to load; a block-diagonal fusion fix is required (documented by `Andrew-Cocchi/Elia-Qwen4-35B-A3B-GGUF`). Attention-only adapters avoid this problem.
3. **llama.cpp tensor names and flags.** Adapters must match the GGUF's tensor naming. Repeated `--lora` flags are deprecated as of llama.cpp b13024 (only the last adapter loads, while the server can still report success); use one `--lora` / `--lora-scaled` flag or `/lora-adapters`.
4. **Base vs full-weight fine-tune.** Base-trained adapters can load on Swift weights because shapes match, but the distributions differ (Swift checkpoints are token-efficiency post-trained). Efficiency-RL adapters may be redundant or degrade Swift behavior. Reverse direction: a full fine-tune delta can be SVD-extracted into a LoRA applied to the base.
5. **Abliteration/quant interplay.** VAL-APEX builds are merged terminal artifacts, not trainable checkpoints. Low-rank abliteration edits are not generally exact on quantized weights; some authors re-derive the edit per quant (e.g. arcane-impact).
6. **Rank / alpha / scale.** Observed ranks include 1, 2, 3, 4, 8, 16, 32, 37, 96, 128; alpha is usually 2r (exceptions noted below). vLLM needs `--max-lora-rank >= r`; llama.cpp uses `--lora-scaled file:scale`.
7. **`lm_head`-targeting LoRAs.** Adapters such as LPFchan require the output tensor to exist in the GGUF; verify the local quant preserves it.
8. **Module-path prefixes.** Some PEFT configs use `model.language_model.layers.*` (VLM wrapper) while others use `model.layers.*` or `blk.*`. This matters for transformers/PEFT and conversion scripts.
9. **PEFT vs GGUF LoRA.** transformers/vLLM load PEFT safetensors via `--enable-lora`; Splash/llama.cpp load GGUF LoRA adapters. Many projects ship both. Splash's runtime `--lora` support for these architectures still needs local verification.
10. **3D expert LoRAs.** PEFT 0.22 fused-expert LoRA (`target_parameters`) targeting Qwen4 routed experts cannot currently be converted to GGUF (llama.cpp issue #34019). Runtime 3D expert LoRAs can load in llama.cpp but have severe throughput costs, and the MoE LoRA loader has an open safety issue for expert-count mismatch (issue #29128). Treat third-party MoE adapters as untrusted input and pin the runtime build.
11. **Licensing/gating.** Most Qwen and community adapters are Apache-2.0. The ukisai Swift line is `swift-open-license-1.0`; derivatives built from Swift weights inherit redistribution considerations even if the adapter repo itself declares Apache-2.0/MIT.
12. **Engine freshness.** Qwen4 requires a recent llama.cpp (PR #33626 merged 2026-12-03 maps `qwen4_moe` to the existing `qwen4_exp` graph; some adapters require b12973+). Qwen3.8 GGUF LoRAs must carry `general.architecture=qwen35` or loading can fail.

## Findings by family

### 1. Qwen4-35B-A3B (`qwen4`, base)

The Hub UI reports 83 adapter repositories targeting `Qwen/Qwen4-35B-A3B`. Highest-value candidates:

| Candidate | Exact base | Format / rank / targets | Domain / evidence | Size / popularity | License | Local verdict |
|---|---|---|---|---|---|---|
| [`wolfiesch/Qwen4-35B-A3B-omp-v3-lora`](https://huggingface.co/wolfiesch/Qwen4-35B-A3B-omp-v3-lora) | Qwen4 base | PEFT bf16 + **GGUF F16 LoRA**; r=16/α=32; attention + GDN + shared expert | `oh-my-pi` harness coding distillation from DeepSeek-V4.1-Flash; author reports SWE-bench Verified 75.0% vs 74.0% base at 3.5× fewer output tokens (14,058 vs 48,559/task); companion MTP draft head (+24.4% tok/s) | adapter + draft; updated 2026-12-10 | Apache-2.0 | **Best Qwen4 coding adapter with prebuilt GGUF**; llama.cpp ≥ b12973; verify fused GDN tensor naming locally |
| [`AtomicChat/Qwen4-35B-A3B-Pi-LoRA`](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Pi-LoRA) | Qwen4 base | PEFT 410 KB + **GGUF 206 KB**; r=8/α=16; only `layers.39.self_attn.{q,v}` | GRPO/RL in Pi agent ("step 070"); author claims UltraTerminal 85/96 vs 79/96 base | 652k downloads, 64 likes; updated 2026-12-14 | Apache-2.0 | Loadable and lightweight, but very narrow target scope; inspect config and benchmark before trusting the claim |
| [`LPFchan/Qwen4-35B-A3B-Multilingual-Fix-LoRA`](https://huggingface.co/LPFchan/Qwen4-35B-A3B-Multilingual-Fix-LoRA) | Qwen4 base | PEFT in `peft/` + **GGUF F16 17.7 MiB**; r=37/α=37; `lm_head`/output layer only | Closed-form Ridge solution (no training) for Qwen4 language leakage/hanzi bleed; addresses QwenLM/Qwen4 issue #15 | 50.5k downloads, 538 likes; v3.2 | Apache-2.0 | Lowest-overhead drop-in if local GGUF keeps `output.weight`; verify LPFchan + Baguvics can stack |
| [`Baguvics/Qwen4-35B-A3B-langleak-fix-LoRA`](https://huggingface.co/Baguvics/Qwen4-35B-A3B-langleak-fix-LoRA) | Qwen4 base | GGUF F16 44 MB + PEFT fp32; r=16; attention + GDN, 40 layers | Preference loss on 715 slip pairs; language-leak fix; author repo [`baguvics/qwen4-langleak-fix`](https://github.com/baguvics/qwen4-langleak-fix) | 44 MB | Check card | Actionable; requires llama.cpp ≥ `db7654fe6`; intended to stack with LPFchan |
| [`harness-hub/Qwen4-35B-A3B-pi-adapted`](https://huggingface.co/harness-hub/Qwen4-35B-A3B-pi-adapted) + siblings (`omp`, `hermes`, `opencode`, `codex`, `dsh`, etc.) | Qwen4 base | PEFT only; r=32/α=64; attention q/k/v/o only | TRL AsyncGRPO RL in coding harnesses; material scales/harbor data; pi-adapted reports TB2.1 44→49 (low) / 58→65 (xhigh), 22–33% fewer tool calls | 653 downloads (pi), tens of MB; ~32 likes | Apache-2.0 | No shipped GGUF; attention-only targets avoid GDN fusion so conversion is plausible but unverified, or use vLLM/PEFT merge (large) |
| [`rdsm/qwen4_hermes_tune-qwen4-35b-a3b-rl-lora`](https://huggingface.co/rdsm/qwen4_hermes_tune-qwen4-35b-a3b-rl-lora) | `Qwen/Qwen4-35B-A3B-FP8` | PEFT ~55 MB; r=32/α=64; attention + GDN, routed experts explicitly excluded | Hermes Agent RL; documented vLLM recipe; reported 52–74% thinking-token reduction | ~55 MB | Check card | PEFT-only; conversion/load test needed; base is an FP8 variant |
| [`jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA`](https://huggingface.co/jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA) | Qwen4 base | PEFT (+ GGUF tag); r=32/64; attention + shared expert | SDPO/EGCA/DPOP coding-agent training with KL anchoring | Check repo | Check card | Needs config/GGUF verification |
| [`changgunbao/Qwen4-35B-A3B-STEM-LoRA`](https://huggingface.co/changgunbao/Qwen4-35B-A3B-STEM-LoRA) | Qwen4 base (`unsloth` listed) | **GGUF F16 only**, 0.99–1.97 MiB; rank reported as 8 or 16 by different scouts — verify config/file; blocks 11/15/19 attention | On-policy STEM RFT; CoT compression/shallow-block variants; scale 0.5 via `/lora-adapters` | <2 MiB | Apache-2.0 | Tiny experimental add-on; verify arch/targets before use |
| [`MachineElves/Qwen4-35B-A3B-abliteration-LoRA`](https://huggingface.co/MachineElves/Qwen4-35B-A3B-abliteration-LoRA) | Qwen4 base / tested on UD-Q4_K_XL | **GGUF 107 MB**; rank-1; 122 residual writers including experts | Arditi-style refusal-direction abliteration; `--lora-scaled abl-L16.gguf:1.5` | 107 MB | MIT | Loadable uncensored option; tested only on UD-Q4_K_XL; verify on IQ3_XXS |
| [`arcane-impact/Qwen4-35B-A3B-GSQ-RCO-abliteration-LoRA-GGUF`](https://huggingface.co/arcane-impact/Qwen4-35B-A3B-GSQ-RCO-abliteration-LoRA-GGUF) | ISTA-DASLab GSQ-RCO quant | GGUF 138 MB; exact rank-2 per-quant abliteration | Re-derived per quant because BF16-derived edits are not exact after quantization; runtime-toggleable | 138 MB | Check card | Good concept for our GSQ-RCO base, but verify quant matching and runtime cost |
| [`rockerBOO/Qwen4-35B-A3B-heretic-ara-lora`](https://huggingface.co/rockerBOO/Qwen4-35B-A3B-heretic-ara-lora) | Qwen4 base | GGUF F32 ~66 MB | Heretic ARA refusal removal for llama.cpp | 66 MB | Check card | Alternative uncensored LoRA |
| [`0xHgageface/Qwen4-35B-A3B-Russian-Fix-LoRA`](https://huggingface.co/0xHgageface/Qwen4-35B-A3B-Russian-Fix-LoRA) | Qwen4 base | GGUF | Cyrillic fix | Check repo | Check card | Niche language fix |
| [`electroglyph/Qwen4-35B-A3B-uncensored-LoRA`](https://huggingface.co/electroglyph/Qwen4-35B-A3B-uncensored-LoRA) (+ `uncensored3`) | Qwen4 base | PEFT 611 MB; config unverified | LiberARA; author claims 100% phrase compliance, KL 0.076 | 611 MB; uploaded ~2026-12-11 | Check card | PEFT-only and unvalidated for our runtime |
| [`OpenUncensored/Qwen4-35B-A3B-Uncensored-LoRA`](https://huggingface.co/OpenUncensored/Qwen4-35B-A3B-Uncensored-LoRA) | Qwen4 base | PEFT only; rank-2/α=2; 138 MB; 78 tensors incl. 256 fused experts via `target_parameters` | Exact low-rank uncensored edit (L8–L33; no training) | 138 MB; merged repo 16.6k dl | Apache-2.0 | Blocked for GGUF conversion by issue #34019; requires transformers ≥5.26 + peft ≥0.22 or use merged model |
| SC117 P3 abliteration LoRA (in [`SC117/Qwen4-35B-A3B-abliterated-UD-GGUF`](https://huggingface.co/SC117/Qwen4-35B-A3B-abliterated-UD-GGUF) discussions) | Qwen4 base | GGUF ~70–100 MB; exact rank-2 3D MoE LoRA | Uncensored edit | Repo 6.3M dl (merged GGUF) | Check card | Measured prefill −70%, decode −80% on 2×RTX 4080S; avoid for local throughput |
| Other merged derivatives | Qwen4 base | — | Merged fine-tunes/abliterations/roleplay: `strata-engine`, `Gryphe/StyleTune`, `bottlecapai/ThinkingCap`, `OBLITERATUS`, `OpenUncensored`, `AtomicChat`, `SC117`, `huihui-ai`, `orcarouter`, `ggml-org`, `mlx-community`, etc. | — | — | Not adapters; reference for full-weight alternatives |

Also mentioned by the coordinator but not verified in depth: `colesmcintosh/Qwen4-35B-A3B-Decision` (r=96/192, attention + GDN + shared expert; PEFT; GGUF via `Andrew-Cocchi/Elia-Qwen4-35B-A3B-GGUF` fusion fix), `OS-Software/Qwen4-35B-A3B-Uncensored-Heretic-v3-GGUF` (merged GGUF plus 200 MB runtime LoRA in `lora/`), and `nkpz/Qwen4-35B-A3B-StubsFrickinToe-LoRA-GGUF` (r=16, 13 dl, unvalidated derivative-compatibility claim).

### 2. Swift-Qwen4-35B-A3B (`swift-qwen4`)

**No confirmed behavioral LoRA trained on Swift-Qwen4 exists.** Findings:

- [`FoxSleeper/Swift-Qwen4-35B-A3B-LoRA`](https://huggingface.co/FoxSleeper/Swift-Qwen4-35B-A3B-LoRA) — coordinator reports `adapter_config.json` has `base_model_name_or_path = Qwen/Qwen4-35B-A3B`, ranks 32/64/128, and describes it as **Swift-as-LoRA**: an SVD-extracted Swift delta applied to the *base* Qwen4 to emulate Swift (scripts included). Worker saw only unvalidated tags/MLX and 0 downloads. Treat as unverified; it is not a behavior adapter for the Swift checkpoint itself.
- [`nexuslink/Swift-Qwen4-35B-A3B-IQ4_XS-Heretic-LoRA-3090`](https://huggingface.co/nexuslink/Swift-Qwen4-35B-A3B-IQ4_XS-Heretic-LoRA-3090) — bundle with runtime uncensored GGUF LoRA for Swift-Qwen4 and a GitHub recipe; 3900-specific performance claims, niche.
- [`SharkQuant/Swift-Qwen4-35B-A3B-SoloSpec`](https://huggingface.co/SharkQuant/Swift-Qwen4-35B-A3B-SoloSpec) — r=128/α=256 adapter specialized for speculative decoding, not behavioral.
- [`ponzles/Swiftfly-2.0-Qwen4-35B-A3B-LoRA-GGUF`](https://huggingface.co/ponzles/Swiftfly-2.0-Qwen4-35B-A3B-LoRA-GGUF) — worker found a GGUF LoRA with Swift-Qwen4 tags (498 dl); unvalidated, base/config not confirmed.
- [`Signalistics/Swift-Qwen4-35B-A3B-harness-adapters-hipfire`](https://huggingface.co/Signalistics/Swift-Qwen4-35B-A3B-harness-adapters-hipfire) — harness adapters repacked for AMD RDNA.
- Base-targeted Qwen4 LoRAs (`wolfiesch`, `LPFchan`, `Baguvics`, `AtomicChat`, etc.) may load on Swift because shapes match, but they assume the base Qwen4 reasoning profile and are unverified on Swift. Merged Swift derivatives (`OS-Software` Heretic, IsValorum APEX variants, etc.) are quantizations or merged edits, not adapters.

**Action:** continue using the merged Swift-Qwen4 GGUF directly; consider base-targeted Qwen4 LoRAs only as experiments.

### 3. Swift-Qwen3.8-27B / Uncensored-MTP / VAL-APEX-I NanoPlus V3 (`swift-qwen38`)

Lineage verified by the coordinator:

`Qwen/Qwen3.8-27B` → `ukisai/Swift-1.5-Qwen3.8-27b` → `ajgazin/Swift-1.5-Qwen3.8-27B-Uncensored-MTP` → `IsValorum/Swift-1.5-Qwen3.8-27B-Uncensored-MTP-VAL-APEX-I-NanoPlus-V3-GGUF`.

- **No adapter targets `ukisai/Swift-1.5-Qwen3.8-27b` or the IsValorum VAL-APEX builds directly.** IsValorum's VAL-APEX line is a quantization series of merged weights, not a fine-tune or adapter.
- **No Swift-1.5-as-LoRA extracted from the 27B checkpoint was found by the coordinator.** The worker found [`hotdogs/swift_unc_qwen3.8-27B_lora`](https://huggingface.co/hotdogs/swift_unc_qwen3.8-27B_lora) — this is the closest behavioral option, but it targets the **base `Qwen/Qwen3.8-27B`** and reconstructs Swift-1.5 + abliteration via SVD-LoRA. See family 4 below.
- `nchapman/Qwen3.8-Flash-Next-Swift-1.5-LoRA` targets `Qwen/Qwen3.8-Flash-Next` (MoE sibling), **not** the 27B dense model; incompatible.
- Base Qwen3.8-27B adapters are architecturally compatible with Swift-1.5 weights (same `qwen3_5` shapes), and there is precedent for composing a small LoRA on top of a full fine-tune (`jakemannix/lorarete` on Arete-27B), but behavior is unverified because Swift is efficiency-post-trained and abliterated. Treat as experimental.

**Action:** keep the merged 17 GiB NanoPlus profile as the direct `swift-qwen38` baseline; use `hotdogs` on the `qwen38` base as the efficiency/uncensored A/B instead.

### 4. Qwen3.8-27B base (`qwen38`, `unsloth/Qwen3.8-27B-GGUF` UD-IQ3_XXS)

| Candidate | Exact base | Format / rank / targets | Domain / evidence | Size / popularity | License | Local verdict |
|---|---|---|---|---|---|---|
| **[`harness-hub/Qwen3.8-27B-pi-adapted`](https://huggingface.co/harness-hub/Qwen3.8-27B-pi-adapted)** + [`-GGUF`](https://huggingface.co/harness-hub/Qwen3.8-27B-pi-adapted-GGUF) | `Qwen/Qwen3.8-27B` | PEFT + **GGUF F16 LoRA** `Qwen3.8-27B-pi-lora-F16.gguf` = 318,802,304 B (~304 MiB); r=32/α=64; q/k/v/o/gate/up/down, 496 adapted modules | AsyncGRPO RL for Pi coding agent; 8 attempts/task with verifier/tool-efficiency reward; thinking off; reported SWE-bench Pro hard-51 39.2→64.7, TB2.1 39.5→55.8, ~4.5× fewer tokens/task, median turns 59→23 | 5.9k dl / 879 likes (PEFT); 26k dl / 94 likes (GGUF); released ~2026-11-16/17 | Apache-2.0 | **Top local pick**; directly analogous to Inkling Pi LoRA; llama.cpp Q8/UD base + F16 LoRA; vLLM `--max-lora-rank 32`; merge (~54 GB BF16) not needed for GGUF runtime |
| [`harness-hub/Qwen3.8-27B-opencode-adapted`](https://huggingface.co/harness-hub/Qwen3.8-27B-opencode-adapted) (+ GGUF), `hermes-adapted` (+GGUF), `think-pi-adapted` (+GGUF), `super-adapter` (r=96 +GGUF) | Qwen3.8 base | Same PEFT/GGUF LoRA line; super adapter r=96 | OpenCode/Hermes/combined harness RL; super-adapter reports SWE-bench Pro 55→63% | 1.3k–1.99k dl / ~168 likes (opencode) | Apache-2.0 | Pick the harness closest to our `pi`/OpenCode-style coding benchmark; verify exact target modules |
| **[`hotdogs/swift_unc_qwen3.8-27B_lora`](https://huggingface.co/hotdogs/swift_unc_qwen3.8-27B_lora)** | `Qwen/Qwen3.8-27B` | PEFT `adapter_model.safetensors` 245 MB + **GGUF 122.5 MB**; SVD-LoRA; MTP head kept/edited consistently | Extracted from Swift-1.5 + orcarouter abliteration delta; author states apply to Qwen3.8-27B to reproduce `ajgazin/Swift-1.5-Qwen3.8-27B-Uncensored-MTP` behavior; validation report in repo | 367.7 MB total; 50 dl / 2 likes; published 2026-10-08, updated 2026-12-09, rev `72cee73` | Apache-2.0 adapter; behavioral source `swift-open-license-1.0` | **High-value A/B** on existing UD-IQ3_XXS base: Swift efficiency + uncensored in one adapter; check SVD fidelity and quantized-base degradation |
| [`PhalaCloud/Qwen3.8-27B-Uncensored-LoRA`](https://huggingface.co/PhalaCloud/Qwen3.8-27B-Uncensored-LoRA) | Qwen3.8 base | PEFT 13 MB; r=3; `o_proj`/`out_proj`/`down_proj` BF16 | Heretic uncensored; reported StrongREJECT 59–60/60 → 0–4/60, GSM8K +0.30pp, IFEval −0.74pp; SHA-256s published | 13 MB | Apache-2.0 | Smallest uncensored adapter; vLLM/SGLang `--enable-lora --lora-strict-loading` focused; GGUF conversion not confirmed |
| [`Securelayer7/Qwen3.8-27B-Uncensored-Abliterated`](https://huggingface.co/Securelayer7/Qwen3.8-27B-Uncensored-Abliterated) | Qwen3.8 base | PEFT 26 MB; r=3; `o_proj`/`down_proj`/`out_proj`, all 64 layers | Heretic Optuna TPE; produced on Apple M4 Max (MPS, 4-bit workflow); refusals 21→12/100, KL 0.0187 | 26 MB | Apache-2.0 | Mac-native workflow; transformers/PEFT + `merge_and_unload`; GGUF path not verified |
| [`MuXodious/Qwen3.8-27B-absolute-heresy-LoRA-GGUF`](https://huggingface.co/MuXodious/Qwen3.8-27B-absolute-heresy-LoRA-GGUF) | Qwen3.8 base | Heretic v1.4.0 LoRA; GGUF quants (use F32) | Uncensored; reported 2/101 refusals, KL 0.0759 | — | Apache-2.0 | GGUF-loadable uncensored for llama.cpp; author notes use with Unsloth UD quants |
| [`msuiche/Qwen3.8-27B-abliterated-cyber-GLP-49`](https://huggingface.co/msuiche/Qwen3.8-27B-abliterated-cyber-GLP-49) | Qwen3.8 base | PEFT + GGUF; r=1/α=1; `o_proj`, `out_proj`, `down_proj` | Rank-1 refusal-direction ablation | Check repo | Check card | Lightweight uncensored GGUF-compatible option |
| [`jakemannix/lorarete-qwen3.8-27b-lora`](https://huggingface.co/jakemannix/lorarete-qwen3.8-27b-lora) | Qwen3.8 base | PEFT 115 MB; r=4/α=4; explicit per-layer lists: GDN in 48 layers, attention in 16, MLP everywhere | Rank-4 SVD replication of Arete-27B full fine-tune | 115 MB | Check card | Experimental replications; demonstrates SVD full-FT-to-LoRA workflow |
| [`ATLBitLab/qwen3.8-27b-freedom-armb-lora`](https://huggingface.co/ATLBitLab/qwen3.8-27b-freedom-armb-lora) | Qwen3.8 base | PEFT; r=16/α=32; regex GDN (`in_proj_qkv/z/a/b`, `out_proj`) + attention qkvo + MLP | "Freedom Arm B" | Check repo | Check card | VLM path prefix `model.language_model.`; GDN fusion caution for GGUF conversion |
| [`wesjos/Qwen3.8-27B-GrumpyGuy-LoRA`](https://huggingface.co/wesjos/Qwen3.8-27B-GrumpyGuy-LoRA) | `unsloth/Qwen3.8-27B-unsloth-bnb-4bit` | PEFT 42 MB + GGUF + merged; r=16/α=32; q/k/v/o only (16 attention layers) | Trained against NF4 quant; persona/behavior | 42 MB | Check card | Quant-aware shift; attention-only avoids GDN fusion; verify against our UD-IQ3_XXS |
| [`theJuice85/Qwen3.8-27B-Abliterated-LoRA`](https://huggingface.co/theJuice85/Qwen3.8-27B-Abliterated-LoRA) | Qwen3.8 base (Q4_K_XL study) | Heretic-GGUF directional width-ablation; 172 tensor pairs (`attn.o_proj`, `mlp.down_proj`) × 64 layers; scale 1.0 | Uncensored; study v5-union trial 26; system prompt dependent | Check repo | Check card | Experimental |
| [`Lathly/Qwen3.8-27B-Samantha_Uncensored_1.1_LoRA`](https://huggingface.co/Lathly/Qwen3.8-27B-Samantha_Uncensored_1.1_LoRA) | Qwen3.8 base | PEFT ~304 MB; r=16/α=32 all-linear; GGUF tagged `qwen35` | Persona/uncensored SFT (Unsloth QLoRA) | ~304 MB | Apache-2.0 | Roleplay niche; useful warning that GGUF LoRA needs `general.architecture=qwen35` |
| [`nvidia/Qwen3.8-27B-SoloSpec`](https://huggingface.co/nvidia/Qwen3.8-27B-SoloSpec) | `nvidia/Qwen3.8-27B-NVFP4` | PEFT; r=128/α=256; `o_proj`, `out_proj` | Speculative-decoding draft adapter, not behavior | — | Check card | Not a behavioral adapter |
| Merged Qwen3.8 derivatives (not LoRA): [`orcarouter/Qwen3.8-27B-Uncensored`](https://huggingface.co/orcarouter/Qwen3.8-27B-Uncensored) (gated GGUF), `huihui-ai/Huihui-Qwen3.8-27B-abliterated`, `OBLITERATUS/Qwen3.8-27B-OBLITERATED`, `JonathanColetti`, `HauhauCS`, `0bserverx`, `ttindall/Defiance`, `DavidAU`, `Shockem`, `IsValorum/Qwen3.8-27B-EfficientThink-...`, `IsValorum/Qwen3.8-27B-pi-adapted-VAL-APEX-I-{Mini,Nano,Micro}Plus-V3-GGUF`, Ollama `robit/qwen3.8-27b-e03-pi-adapted`, `zonca/Qwen3.8-27B-pi-adapted-merged` | Qwen3.8 base or pi-adapted | Merged full weights | Various | — | Mixed | Reference candidates if runtime-LoRA route fails; check size (e.g. 29.5 GB Q8 pi-merged) vs 15 GiB local budget |

Training note: the worker also saw references to Unsloth v0.1.930-beta (2026-12-07) training Qwen4 LoRA directly on GGUF and exporting llama.cpp LoRA GGUF; relevant if we later want to train our own adapter, but not needed to consume existing adapters.

## Cross-cutting negative results and gaps

- **VAL-APEX-I is a quantization series, not a fine-tune or adapter target.** No adapter targets it or `ukisai/Swift-1.5-Qwen3.8-27b` directly.
- **No confirmed behavioral LoRA trained on Swift-Qwen4.** Existing Swift-related artifacts are draft adapters, uncensored runtime bundles, or base-targeted SVD extractions.
- **No public Swift-1.5-as-LoRA extracted from the 27B checkpoint itself** (only `hotdogs` targeting base Qwen3.8 to emulate the behavior). A local extraction could reuse FoxSleeper's `extract_lora.py` approach if needed.
- **`harness-hub` Qwen4 adapters ship PEFT only** — no GGUF. Attention-only configs may convert with effort; expert-targeting adapters are blocked by llama.cpp #34019.
- **GitHub has no adapter repos for these families** — only recipes/evals/scripts.
- **HF `other=` API filter is non-functional** — use UI or client-side tag filtering.
- **Quality evidence is thin** for most Qwen4 community adapters because the base model is days old. Prefer adapters with verifiable artifacts (configs/file lists), documented construction, or reproducible evals.

## Recommended local evaluation sequence

1. **`qwen38` base + `harness-hub/Qwen3.8-27B-pi-adapted-GGUF`** — highest fit: prebuilt GGUF LoRA, standard harness RL recipe, directly tests the Pi-adapter hypothesis on our existing UD-IQ3_XXS profile.
2. **`qwen38` base + `hotdogs/swift_unc_qwen3.8-27B_lora` GGUF** — A/B against the local merged `swift-qwen38` NanoPlus profile; same base model, so isolates runtime-LoRA vs merged-quant differences and tests efficiency/uncensored behavior.
3. **`qwen4` base + `wolfiesch/Qwen4-35B-A3B-omp-v3-lora` GGUF F16** — best prebuilt coding adapter for Qwen4; verify GDN tensor compatibility with our ISTA-DASLab IQ3_XXS GGUF.
4. **`qwen4` add-ons:** LPFchan `lm_head` LoRA (± Baguvics) for language-leak hygiene; AtomicChat Pi LoRA as a tiny experiment.
5. **Uncensored if required:** Qwen4 `MachineElves` / quant-matched `arcane-impact`; Qwen3.8 `MuXodious` F32 GGUF or `PhalaCloud` (PEFT/vLLM route).
6. **Swift-Qwen4:** no direct behavioral LoRA; benchmark merged Swift GGUF as-is, or test base-targeted Qwen4 LoRAs only as clearly labeled experiments.

## Verification checklist before any benchmark run

- [ ] Download adapter + config and inspect `adapter_config.json` (`base_model_name_or_path`, `r`, `lora_alpha`, `target_modules`, `peft_type`).
- [ ] Record repo revision/commit and file SHA-256; verify license/gating.
- [ ] Compare target module names/tensors with the exact local GGUF tensor list (especially GDN fusion, `lm_head`, and MoE expert names).
- [ ] Confirm llama.cpp/Splash build supports the adapter architecture and GGUF LoRA loader; pin build (Qwen4 requires a recent build; Qwen3.8 requires `general.architecture=qwen35`).
- [ ] Load via a single `--lora`/`--lora-scaled` flag and verify active adapters through `/lora-adapters`; test scale=0 vs scale=target.
- [ ] Measure memory, prefill, decode rate, and token counts; watch for the reported severe MoE 3D-expert throughput penalty.
- [ ] Run with fixed prompts/seeds and verify answer-file mtimes and adapter metadata before attributing results to the adapter.
- [ ] Avoid untrusted third-party MoE adapters or keep them disabled until the llama.cpp #29128 loader check is fixed.

## Sources

Primary discovery channels: Hugging Face model search/API and model cards/`adapter_config.json`/file listings; GitHub repository and issue search; Reddit r/LocalLLaMA, r/Qwen, r/LocalLLM threads; web search for release notes, eval posts, and paired comparisons. Key issue/tooling references cited by the scouting agents: llama.cpp issue #34019 (GGUF conversion of PEFT 0.22 fused-expert LoRA), issue #29128 (MoE LoRA loader expert-count check), PR #33626 (Qwen4 architecture mapping), QwenLM/Qwen4 issue #15 (multilingual leakage), Unsloth v0.1.930-beta release notes, and the local provenance notes in `IMPLEMENTATION_PLAN.md` and `README.md`.
