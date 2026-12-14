#!/bin/zsh
# Foreground Pi trial with the adapted NanoPlus GGUF and Splash 1.8.1.
set -euo pipefail

PORT="${PORT:-8090}"
MEM="${MEM:-13G}"
SPLASH=/opt/homebrew/bin/splash
DRAFTER="$HOME/.cache/huggingface/hub/models--incoai--Inkling-2-Mini-DFlash2/snapshots/4f9088ea66c21f2b99ed657d1941c306b03e84d2"
MODEL_ID="IsValorum/Inkling-2-Mini-pi-adapted-APEX-I-NanoPlus-V2.1-GGUF"
MODEL="${MODEL:-$HOME/models/Inkling-pi-adapted-NanoPlus/Inkling-2-Mini-pi-adapted-APEX-I-NanoPlus-V2.1.gguf}"

if (( $# )); then
  echo "Usage: ./serve.sh (Pi-adapted NanoPlus only)" >&2
  exit 2
fi

for file in "$MODEL" "$DRAFTER/config.json" "$DRAFTER/model.safetensors"; do
  [[ -f "$file" && -r "$file" && -s "$file" ]] || { echo "missing or unreadable: $file" >&2; exit 1 }
done
if [[ "$(stat -f %z -L "$MODEL")" != 10981551616 ]]; then
  echo "Unexpected size for Pi-adapted NanoPlus: $MODEL" >&2
  exit 1
fi

echo "Serving $MODEL_ID as inkling-pi on 127.0.0.1:$PORT (Metal budget $MEM)"
exec "$SPLASH" serve --model "$MODEL_ID" --model-dir "$MODEL" \
  --draft-model "$DRAFTER" --served-model-name inkling-pi --announce-served-name \
  --language-only --offline --no-webui \
  --host 127.0.0.1 --port "$PORT" \
  --max-memory "$MEM" --max-context 65521 --idle-release 10m \
  --max-concurrent-requests 1 --max-cache-disk 0
