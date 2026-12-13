#!/bin/zsh
# Serve Inkling for the pi harness on a fixed port. Args mirror GemmaChat's
# OllamaService .inklingApex recipe (splash 1.8.1).
set -euo pipefail

PORT="${PORT:-8090}"
MEM="${MEM:-13G}"
SPLASH=/opt/homebrew/bin/splash
DRAFTER="$HOME/.cache/huggingface/hub/models--incoai--Inkling-2-Mini-DFlash2/snapshots/4f9088ea66c21f2b99ed657d1941c306b03e84d2"
# Default: pi-adapted NanoPlus. Override with MODEL=/path/to.gguf serve.sh
MODEL="${MODEL:-$HOME/models/Inkling-pi-adapted-NanoPlus/Inkling-2-Mini-pi-adapted-APEX-I-NanoPlus-V2.1.gguf}"

[ -f "$MODEL" ] || { echo "model file missing: $MODEL" >&2; exit 1 }

extra=()
if [ -n "${DRAFTER:-}" ] && [ -d "$DRAFTER" ]; then
  extra+=(--model-dir "$MODEL:h" --draft-model "$DRAFTER")
fi

echo "serving $(basename "$MODEL") on 127.0.0.1:$PORT (mem $MEM, drafter $([-n "${DRAFTER:-}" ] && echo on || echo off))"
exec "$SPLASH" serve --model "$MODEL" \
  --language-only --offline --no-webui \
  --host 127.0.0.1 --port "$PORT" \
  --max-memory "$MEM" --max-context 65521 \
  --max-concurrent-requests 1 --max-cache-disk 0 \
  "${extra[@]}"
