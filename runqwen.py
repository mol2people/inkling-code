#!/Users/bulat/micromamba/envs/inkling/bin/python
"""Run the 21-question Python REPL screen on the three local Qwen models."""

import argparse
import json
import os
import shlex
import signal
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

if __name__ == "__main__":
    sys.dont_write_bytecode = True  # Keep dry runs from writing local import caches.

import inkling
from runboth import RUNS

ROOT = Path(__file__).resolve().parent
HOST = "127.0.0.1"
PORT = 8091
BASE = f"http://{HOST}:{PORT}"
OFFLINE = {"HF_HUB_OFFLINE": "1", "HF_HUB_DISABLE_TELEMETRY": "1"}
QWEN4_FLAGS = ("--kv-format", "nvfp4", "--ple-memory", "256M")
SWIFT_GGUF = Path.home() / "models/Swift-1.5-Qwen3.8-27B-Uncensored-VAL-APEX-I-NanoPlus-V3.gguf"
QWEN38_SNAP = (
    Path.home() / ".cache/huggingface/hub/models--unsloth--Qwen3.8-27B-GGUF"
    / "snapshots"
)
QWEN38_GGUF = next(iter(sorted(QWEN38_SNAP.glob("*/Qwen3.8-27B-UD-IQ3_XXS.gguf"))))
MODELS = {
    "qwen4": (
        "ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF:IQ3_XXS",
        "qwen4-12g-ck", "12G", "65536", QWEN4_FLAGS,
    ),
    "swift-qwen4": (
        "ukisai/Swift-Qwen4-35B-A3B-GSQ-RCO-GGUF:IQ3_XXS",
        "swift-qwen4-12g-ck", "12G", "65536", QWEN4_FLAGS,
    ),
    "swift-qwen38": (
        "IsValorum/Swift-1.5-Qwen3.8-27B-Uncensored-MTP-VAL-APEX-I-NanoPlus-V3-GGUF",
        "swift-qwen38-nanoplus-17g-ck", "17G", "65521", ("--model-dir", str(SWIFT_GGUF)),
    ),
    # Dense 27B: needs 14.3 GB with reserves (OOMs at 12G); 65k context does
    # not fit in 15G, splash caps it at 57,329 tokens (ample for this bench).
    "qwen38": (
        "unsloth/Qwen3.8-27B-GGUF",
        "qwen38-ud-iq3xxs-15g-ck", "15G", "57329", ("--model-dir", str(QWEN38_GGUF)),
    ),
}
LOCAL_HTTP = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def commands(model):
    model_id, profile, memory, context, extra = MODELS[model]
    alias = f"{model}-bench"
    serve = [
        str(inkling.SPLASH_BIN), "serve", "--model", model_id,
        "--served-model-name", alias, "--announce-served-name",
        "--language-only", "--offline", "--no-webui", "--host", HOST, "--port", str(PORT),
        "--max-memory", memory, "--max-context", context,
        "--max-concurrent-requests", "1", "--max-cache-disk", "0", *extra,
    ]
    benchmarks = [
        [sys.executable, str(ROOT / "bench.py"), "--suite", suite, *ids,
         "--model", alias, "--profile", profile, "--base-url", f"{BASE}/v1",
         "--agentic", "10", "--repl", "--check-tool", "--question-budget", "900"]
        for suite, ids in RUNS
    ]
    return profile, serve, benchmarks


def require_idle():
    cfg = inkling.config_from_env()
    check = subprocess.run(
        ["/usr/bin/pgrep", "-f", r"[r]unboth\.py([[:space:]]|$)"],
        capture_output=True, text=True,
    )
    if check.returncode == 0:
        raise RuntimeError("runboth.py is running")
    if check.returncode != 1:
        raise RuntimeError(f"could not check for runboth.py: {check.stderr.strip()}")
    if (cfg.use_launchd and inkling.job_bootstrapped(cfg)) or inkling.port_open(cfg):
        raise RuntimeError("an Inkling session is active")
    with socket.socket() as sock:
        sock.settimeout(1.0)
        if sock.connect_ex((HOST, PORT)) == 0:
            raise RuntimeError(f"port {PORT} already has a listener")


def wait_ready(server):
    deadline = time.monotonic() + 300
    while time.monotonic() < deadline:
        if server.poll() is not None:
            raise RuntimeError(f"Splash exited during startup with status {server.returncode}")
        try:
            with LOCAL_HTTP.open(f"{BASE}/ready", timeout=2) as ready:
                if ready.status == 200:
                    with LOCAL_HTTP.open(f"{BASE}/status", timeout=2) as response:
                        status = json.load(response)
                    instance = status.get("instance") or {}
                    if instance.get("pid") == server.pid and server.poll() is None:
                        return
        except (urllib.error.URLError, OSError, json.JSONDecodeError):
            pass
        time.sleep(1)
    raise RuntimeError("Splash did not become ready within 300 seconds")


def stop(server):
    if server.poll() is None:
        server.terminate()
        try:
            server.wait(timeout=45)
        except subprocess.TimeoutExpired:
            server.kill()
            server.wait()


def run(profile, serve, benchmarks):
    require_idle()
    log_path = ROOT / "runs" / profile / "splash.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    print(f"\n{profile} Splash log: {log_path}", flush=True)
    print(f"$ {shlex.join(serve)}", flush=True)
    with log_path.open("a") as log:
        log.write(f"\n=== {time.strftime('%Y-%m-%d %H:%M:%S %z')} {shlex.join(serve)} ===\n")
        log.flush()
        server = subprocess.Popen(
            serve, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
            env=os.environ | OFFLINE, start_new_session=True,
        )
        try:
            wait_ready(server)
            failed = False
            for command in benchmarks:
                print(f"$ {shlex.join(command)}", flush=True)
                result = subprocess.run(command)
                if server.poll() is not None:
                    raise RuntimeError(f"Splash exited during the benchmark with status {server.returncode}")
                if result.returncode == 1:
                    print(f"{profile} {command[3]} had question failures", file=sys.stderr, flush=True)
                    failed = True
                elif result.returncode != 0:
                    raise RuntimeError(f"bench.py exited with status {result.returncode}")
            return failed
        finally:
            stop(server)


def terminate(signum, _frame):
    raise SystemExit(128 + signum)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", choices=MODELS, action="append",
                        help="select a model (repeat to select several; default: all)")
    parser.add_argument("--dry-run", action="store_true", help="print commands without launching them")
    args = parser.parse_args()
    selected = [model for model in MODELS if not args.model or model in args.model]
    plans = [commands(model) for model in selected]
    if args.dry_run:
        offline = [f"{key}={value}" for key, value in OFFLINE.items()]
        for profile, serve, benchmarks in plans:
            print(f"{profile}")
            print(shlex.join([*offline, *serve]))
            for command in benchmarks:
                print(shlex.join(command))
        return 0

    signal.signal(signal.SIGTERM, terminate)
    try:
        if "swift-qwen38" in selected and not (SWIFT_GGUF.is_file() and os.access(SWIFT_GGUF, os.R_OK)):
            raise RuntimeError(f"missing or unreadable local GGUF: {SWIFT_GGUF}")
        if not os.access(inkling.SPLASH_BIN, os.X_OK):
            raise RuntimeError(f"missing or non-executable: {inkling.SPLASH_BIN}")
        failed = False
        for profile, serve, benchmarks in plans:
            failed |= run(profile, serve, benchmarks)
        return int(failed)
    except (OSError, RuntimeError) as error:
        print(f"runqwen.py: {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
