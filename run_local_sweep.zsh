#!/usr/bin/env zsh
# Local 7-arm sweep on port 8090, one engine per model family.
# Live output: run under `caffeinate` and pipe through `tee`
#   (the script exports PYTHONUNBUFFERED=1 so bench output is not buffered).
set -u
export PYTHONUNBUFFERED=1

ROOT=/Users/bulat/Documents/inkling-code
cd "$ROOT" || exit 1

PY=/Users/bulat/micromamba/envs/inkling/bin/python
MLX_PY="$HOME/micromamba/envs/mlx/bin/python"
DSPARK_PY="$HOME/micromamba/envs/mlx-dspark/bin/python"
SPLASH=/opt/homebrew/bin/splash
LLAMA_SERVER=/opt/homebrew/bin/llama-server
HOST=127.0.0.1
PORT=8090
BASE="http://$HOST:$PORT"
LOG_DIR="${SWEEP_LOG_DIR:-$ROOT/runs/local-sweep}"

mkdir -p "$LOG_DIR" || exit 1

SERVER_PID=""
SERVER_LOG=""
SERVER_ENGINE=""
BENCH_PID=""
FAILURES=()

alive() {
  local state
  state=$(ps -p "$1" -o stat= 2>/dev/null) || return 1
  [[ -n "$state" && "$state" != Z* ]]
}

port_in_use() {
  lsof -nP -iTCP:"$PORT" -sTCP:LISTEN >/dev/null 2>&1
}

wait_port_free() {
  local i
  for i in {1..30}; do
    if ! port_in_use; then return 0; fi
    sleep 1
  done
  return 1
}

abort() {
  echo "ERROR: $*" >&2
  exit 1
}

require_exec() {
  [[ -x "$1" ]] || abort "missing or non-executable: $1"
}

require_file() {
  [[ -f "$1" && -r "$1" ]] || abort "missing or unreadable file: $1"
}

require_dir() {
  [[ -d "$1" ]] || abort "missing directory: $1"
}

stop_server() {
  local pid="${SERVER_PID:-}"
  SERVER_PID=""
  [[ -z "$pid" ]] && return 0
  if alive "$pid"; then
    kill -TERM "$pid" 2>/dev/null || true
    local killer
    ( sleep 20; kill -KILL "$pid" 2>/dev/null || true ) &
    killer=$!
    wait "$pid" 2>/dev/null || true
    kill "$killer" 2>/dev/null || true
    wait "$killer" 2>/dev/null || true
  else
    wait "$pid" 2>/dev/null || true
  fi
}

cleanup() {
  trap - INT TERM EXIT
  if [[ -n "${BENCH_PID:-}" ]]; then
    kill -TERM "$BENCH_PID" 2>/dev/null || true
    wait "$BENCH_PID" 2>/dev/null || true
    BENCH_PID=""
  fi
  stop_server
}

trap cleanup EXIT
trap 'echo; echo "Interrupted; stopping server..."; exit 130' INT
trap 'echo; echo "Terminated; stopping server..."; exit 143' TERM

health_check() {
  local engine="$1" body curl_rc
  case "$engine" in
    splash)
      curl --noproxy '*' -fsS --max-time 2 "$BASE/ready" >/dev/null 2>&1
      ;;
    llama)
      curl --noproxy '*' -fsS --max-time 2 "$BASE/health" >/dev/null 2>&1
      ;;
    mlx_vlm)
      body=$(curl --noproxy '*' -fsS --max-time 2 "$BASE/health" 2>/dev/null)
      curl_rc=$?
      (( curl_rc == 0 )) || return 1
      printf '%s' "$body" | "$PY" -c '
import json, sys
try:
    d = json.load(sys.stdin)
except Exception:
    sys.exit(1)
if d.get("preload_failures"):
    sys.exit(3)
sys.exit(0 if d.get("model_ready") is True else 1)
'
      ;;
    dspark)
      body=$(curl --noproxy '*' -fsS --max-time 2 "$BASE/health" 2>/dev/null)
      curl_rc=$?
      (( curl_rc == 0 )) || return 1
      printf '%s' "$body" | "$PY" -c '
import json, sys
try:
    d = json.load(sys.stdin)
except Exception:
    sys.exit(1)
if d.get("error"):
    sys.exit(3)
sys.exit(0 if d.get("status") == "ok" else 1)
'
      ;;
    *)
      echo "ERROR: unknown engine $engine" >&2
      return 3
      ;;
  esac
}

launch_server() {
  local profile="$1" engine="$2"
  shift 2
  SERVER_ENGINE="$engine"
  SERVER_LOG="$LOG_DIR/${profile}-server.log"
  : > "$SERVER_LOG"
  echo ""
  echo "============================================================"
  echo "=== $(date '+%Y-%m-%d %H:%M:%S') starting $profile [$engine]"
  echo "=== server log: $SERVER_LOG"
  echo "=== cmd: $*"
  "$@" >> "$SERVER_LOG" 2>&1 &
  SERVER_PID=$!
  echo "=== pid $SERVER_PID"
}

wait_ready() {
  local profile="$1" engine="$2" timeout="${3:-300}"
  local start=$SECONDS elapsed last_report=-5 rc line
  echo "=== waiting for $profile to become ready ..."
  while (( SECONDS - start < timeout )); do
    if ! alive "$SERVER_PID"; then
      echo "ERROR: $profile server exited during startup (log: $SERVER_LOG)" >&2
      tail -n 80 "$SERVER_LOG" >&2 || true
      return 1
    fi
    rc=0
    health_check "$engine" || rc=$?
    if (( rc == 0 )); then
      echo "=== $profile ready after $((SECONDS - start))s (log: $SERVER_LOG)"
      return 0
    elif (( rc == 3 )); then
      echo "ERROR: $profile reported a preload/engine failure (log: $SERVER_LOG)" >&2
      tail -n 80 "$SERVER_LOG" >&2 || true
      return 1
    fi
    elapsed=$((SECONDS - start))
    if (( elapsed - last_report >= 5 )); then
      last_report=$elapsed
      line=$(tail -n 1 "$SERVER_LOG" 2>/dev/null | tr -d '\r')
      if [[ -n "$line" ]]; then
        print -r -- "    ... ${elapsed}s: ${line[1,200]}"
      else
        print -r -- "    ... ${elapsed}s: loading"
      fi
    fi
    sleep 1
  done
  echo "ERROR: $profile not ready after ${timeout}s (log: $SERVER_LOG)" >&2
  tail -n 80 "$SERVER_LOG" >&2 || true
  return 1
}

run_bench() {
  local profile="$1"
  shift
  echo "--- $(date '+%H:%M:%S') bench.py $*"
  "$PY" bench.py "$@" &
  BENCH_PID=$!
  local died=0
  while alive "$BENCH_PID"; do
    if ! alive "$SERVER_PID"; then
      died=1
      break
    fi
    sleep 1
  done
  if (( died )); then
    echo "ERROR: server for $profile exited during benchmark (log: $SERVER_LOG)" >&2
    kill -TERM "$BENCH_PID" 2>/dev/null || true
    wait "$BENCH_PID" 2>/dev/null || true
    BENCH_PID=""
    tail -n 80 "$SERVER_LOG" >&2 || true
    return 90
  fi
  local rc=0
  wait "$BENCH_PID" || rc=$?
  BENCH_PID=""
  if ! alive "$SERVER_PID"; then
    echo "ERROR: server for $profile exited during benchmark (log: $SERVER_LOG)" >&2
    tail -n 80 "$SERVER_LOG" >&2 || true
    return 90
  fi
  return "$rc"
}

run_suite() {
  local profile="$1" model="$2" rc=0
  run_bench "$profile" \
    --suite coding-20 --ids 1,5,9,12,15,19 \
    --profile "$profile" --model "$model" \
    --agentic 10 --repl --check-tool --question-budget 900 --temperature 1.0
  rc=$?
  if (( rc == 90 )); then
    return 2
  elif (( rc != 0 )); then
    echo "WARNING: $profile coding-20 bench exited $rc (question failures are data); continuing" >&2
  fi

  run_bench "$profile" \
    --suite testset2/python \
    --profile "$profile" --model "$model" \
    --agentic 10 --repl --check-tool --question-budget 900 --temperature 1.0
  rc=$?
  if (( rc == 90 )); then
    return 2
  elif (( rc != 0 )); then
    echo "WARNING: $profile testset2/python bench exited $rc (question failures are data)" >&2
  fi
  return 0
}

run_arm() {
  local profile="$1" model_for_bench="$2" rc=0
  if ! wait_ready "$profile" "$SERVER_ENGINE" 300; then
    FAILURES+=("$profile: server did not become ready")
    stop_server
    wait_port_free || echo "WARNING: port $PORT still busy after stopping $profile" >&2
    return 0
  fi
  run_suite "$profile" "$model_for_bench" || rc=$?
  if (( rc != 0 )); then
    FAILURES+=("$profile: bench/server failure rc=$rc")
  fi
  stop_server
  if ! wait_port_free; then
    echo "WARNING: port $PORT still busy after stopping $profile" >&2
  fi
  echo "=== $(date '+%Y-%m-%d %H:%M:%S') finished $profile (rc=$rc)"
  sleep 2
  return 0
}

# --- arms ---------------------------------------------------------------------

arm_lfm3_gguf() {
  local profile=lfm3-1.7b-gguf-ck
  local target="$HOME/models/LFM3-1.7B-GGUF/LFM3-1.7B-QAD-Q4_0.gguf"
  local draft="$HOME/models/LFM3-1.7B-GGUF/LFM3-1.7B-DSpark-Q8_0.gguf"
  launch_server "$profile" llama \
    env LLAMA_ARG_CACHE_RAM=0 "$LLAMA_SERVER" \
      -m "$target" -md "$draft" \
      --spec-type draft-dspark --spec-draft-n-max 4 \
      -c 32768 -np 1 --alias "$profile" \
      --host "$HOST" --port "$PORT" --no-webui --offline --jinja
  run_arm "$profile" "$profile"
}

arm_lfm3_mlx() {
  local profile=lfm3-1.7b-mlx-8bit-ck
  local model="$HOME/models/LFM3-1.7B-MLX-8bit"
  launch_server "$profile" mlx_vlm \
    env HF_HUB_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1 \
      APC_ENABLED=1 APC_DISK_ENABLED=0 \
    "$MLX_PY" -m mlx_vlm.server \
      --host "$HOST" --port "$PORT" \
      --model "$model" --prefill-step-size 512 --max-num-seqs 1 --max-kv-size 49152
  run_arm "$profile" "$model"
}

arm_nanbeige() {
  local profile=nanbeige4.3-3b-mlx-4bit-ck
  local model=barozp/Nanbeige4.3-3B-MLX-4bit
  local drafter=Nanbeige/Nanbeige4.3-3B-Dflash2
  local bootstrap='import gc, sys, mlx.core as mx, mlx_dspark.server as s; mx.set_cache_limit(10**9); run = s.dflash_generate; s.dflash_generate = lambda *a, **k: (run(*a, **k), gc.collect())[0]; from mlx_dspark.cli import main; sys.exit(main())'
  launch_server "$profile" dspark \
    env HF_HUB_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1 \
    "$DSPARK_PY" -c "$bootstrap" serve --mode dflash \
      --model "$model" --drafter "$drafter" \
      --host "$HOST" --port "$PORT" \
      --context-window 32768 --max-tokens-cap 32768 --no-prefix-cache
  run_arm "$profile" "$model"
}

arm_bonsai() {
  local profile=ternary-bonsai-27b-ck
  launch_server "$profile" splash \
    env HF_HUB_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1 "$SPLASH" serve \
      --model prism-ml/Ternary-Bonsai-2.5-27B-GGUF:PQ2_0 \
      --served-model-name "$profile" --announce-served-name \
      --language-only --offline --no-webui \
      --host "$HOST" --port "$PORT" \
      --max-memory 14G --max-context 32768 \
      --max-concurrent-requests 1 --max-cache-disk 0
  run_arm "$profile" "$profile"
}

arm_minicpm() {
  local profile=minicpm5-15b-mlx-ck
  local model="$HOME/models/MiniCPM5-15B-A2.5B-MLX"
  launch_server "$profile" mlx_vlm \
    env HF_HUB_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1 \
      APC_ENABLED=1 APC_DISK_ENABLED=0 APC_BLOCK_SIZE=128 APC_NUM_BLOCKS=256 \
    "$MLX_PY" -m mlx_vlm.server \
      --host "$HOST" --port "$PORT" \
      --model "$model" --prefill-step-size 512 --max-kv-size 49152
  run_arm "$profile" "$model"
}

arm_inkling_apex() {
  local profile=inkling-apex-base-14g-ck
  local model_id=IsValorum/Inkling-2-Mini-APEX-I-NanoPlus-V2.1-GGUF
  local model="$HOME/models/Inkling-2-Mini-APEX-NanoPlus/Inkling-2-Mini-APEX-I-NanoPlus-V2.1.gguf"
  local drafter="$HOME/.cache/huggingface/hub/models--incoai--Inkling-2-Mini-DFlash2/snapshots/4f9088ea66c21f2b99ed657d1941c306b03e84d2"
  launch_server "$profile" splash \
    env HF_HUB_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1 "$SPLASH" serve \
      --model "$model_id" --model-dir "$model" --draft-model "$drafter" \
      --served-model-name "$profile" --announce-served-name \
      --language-only --offline --no-webui \
      --host "$HOST" --port "$PORT" \
      --max-memory 14G --max-context 65536 \
      --max-concurrent-requests 1 --max-cache-disk 0
  run_arm "$profile" "$profile"
}

arm_inkling_ud() {
  local profile=inkling-ud-base-14g-ck
  launch_server "$profile" splash \
    env HF_HUB_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1 "$SPLASH" serve \
      --model unsloth/Inkling-2-Mini-GGUF:UD-IQ3_XXS \
      --served-model-name "$profile" --announce-served-name \
      --language-only --offline --no-webui \
      --host "$HOST" --port "$PORT" \
      --max-memory 14G --max-context 65536 \
      --max-concurrent-requests 1 --max-cache-disk 0
  run_arm "$profile" "$profile"
}

# --- preflight ----------------------------------------------------------------

preflight() {
  require_exec "$PY"
  require_exec "$MLX_PY"
  require_exec "$DSPARK_PY"
  require_exec "$SPLASH"
  require_exec "$LLAMA_SERVER"
  command -v curl >/dev/null || abort "curl not found"
  command -v lsof >/dev/null || abort "lsof not found"

  require_file "$HOME/models/LFM3-1.7B-GGUF/LFM3-1.7B-QAD-Q4_0.gguf"
  require_file "$HOME/models/LFM3-1.7B-GGUF/LFM3-1.7B-DSpark-Q8_0.gguf"
  require_file "$HOME/models/LFM3-1.7B-MLX-8bit/config.json"
  require_file "$HOME/models/LFM3-1.7B-MLX-8bit/model.safetensors"
  require_file "$HOME/models/MiniCPM5-15B-A2.5B-MLX/config.json"
  require_file "$HOME/models/MiniCPM5-15B-A2.5B-MLX/model.safetensors"
  require_dir "$HOME/.cache/huggingface/hub/models--barozp--Nanbeige4.3-3B-MLX-4bit/snapshots/e6193fbd567ea24853065f9ff554557051cf2472"
  require_dir "$HOME/.cache/huggingface/hub/models--Nanbeige--Nanbeige4.3-3B-Dflash2/snapshots/0cf2149218bd5ea806c0e7c0760b146b036bd2c4"
  require_file "$HOME/.cache/huggingface/hub/models--prism-ml--Ternary-Bonsai-2.5-27B-GGUF/snapshots/28a7093cc25bc151cc2b284c5570f12ce343fdcf/Ternary-Bonsai-2.5-27B-PQ2_0.gguf"
  require_file "$HOME/models/Inkling-2-Mini-APEX-NanoPlus/Inkling-2-Mini-APEX-I-NanoPlus-V2.1.gguf"
  require_file "$HOME/.cache/huggingface/hub/models--incoai--Inkling-2-Mini-DFlash2/snapshots/4f9088ea66c21f2b99ed657d1941c306b03e84d2/config.json"
  require_file "$HOME/.cache/huggingface/hub/models--incoai--Inkling-2-Mini-DFlash2/snapshots/4f9088ea66c21f2b99ed657d1941c306b03e84d2/model.safetensors"
  require_file "$HOME/.cache/huggingface/hub/models--unsloth--Inkling-2-Mini-GGUF/snapshots/8078d149286eec7193795413b9e0643da6d11fa1/Inkling-2-Mini-UD-IQ3_XXS.gguf"
  require_file "$ROOT/benchmarks/coding-20/prompts.jsonl"
  require_file "$ROOT/benchmarks/testset2/python/prompts.jsonl"
  require_file "$ROOT/runs/code-quality-agents-ts2/build_bundle.py"
  require_file "$ROOT/runs/code-quality-agents-ts2/check_answers.py"

  if port_in_use; then
    abort "port $PORT is already in use: $(lsof -nP -iTCP:"$PORT" -sTCP:LISTEN | tail -n +2 | tr '\n' ';')"
  fi
}

# --- main ---------------------------------------------------------------------

preflight

echo "=== local sweep logs: $LOG_DIR ==="
echo "=== $(date '+%Y-%m-%d %H:%M:%S') starting 7 arms on $BASE ==="

arm_lfm3_gguf
arm_lfm3_mlx
arm_nanbeige
arm_bonsai
arm_minicpm
arm_inkling_apex
arm_inkling_ud

echo ""
echo "=== $(date '+%Y-%m-%d %H:%M:%S') sweep arms complete ==="
if (( ${#FAILURES[@]} > 0 )); then
  echo "Arms with failures:"
  for failure in "${FAILURES[@]}"; do
    echo "  - $failure"
  done
else
  echo "All arms started and ran to completion."
fi

echo ""
echo "=== $(date '+%Y-%m-%d %H:%M:%S') grading testset2/python ==="
GRADING_RC=0
"$PY" runs/code-quality-agents-ts2/build_bundle.py || GRADING_RC=1
"$PY" runs/code-quality-agents-ts2/check_answers.py || GRADING_RC=1

echo "=== $(date '+%Y-%m-%d %H:%M:%S') done ==="
if (( ${#FAILURES[@]} > 0 || GRADING_RC != 0 )); then
  exit 1
fi
exit 0
