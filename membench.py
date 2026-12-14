#!/Users/bulat/Documents/inkling-code/.micromamba/env/bin/python
"""Memory-vs-streaming sweep: resident experts and token speed per --max-memory.

For each managed profile (apex-pi, ud-pi) and each memory budget, start the
managed session with an explicit --max-memory override, measure what is
resident (experts_resident/experts_total from /status) and how fast the model
generates on a fixed load, then stop. Streaming costs show up directly as
lower tok/s when residency drops.

Protocol per point (~5-8 min):
    inkling stop
    inkling start --model KEY --max-memory NG
    status cold residency -> warmup gen (64 tok) -> 3 timed gens (384 tok, temp 0)
    status residency after demand
    inkling stop

Results append to runs/memsweep/memsweep.csv; a summary table prints at the
end and after every point (Ctrl-C safe: completed points are kept).
"""

import argparse
import csv
import statistics
import subprocess
import sys
import time
import urllib.request
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import inkling  # noqa: E402  (probe_status, Config, ...)

INKLING = Path.home() / ".local/bin/inkling"
OUT_DIR = ROOT / "runs/memsweep"
CSV_PATH = OUT_DIR / "memsweep.csv"

BUDGETS = ["11G", "12G", "13G", "14G", "15G"]
MODELS = ["apex-pi", "ud-pi"]
MAX_TOKENS = 384
REPS = 3
PROMPT = ("List the integers from 1 to 60. For each one, output the number, "
          "its square, and its cube, one per line, in the format "
          "n n^2 n^3. Start now.")


def sh(cmd: list[str]) -> int:
    return subprocess.run([str(c) for c in cmd],
                          stdout=subprocess.DEVNULL).returncode


def generate(cfg, max_tokens: int) -> tuple[float, int]:
    """One completion; returns (wall_s, completion_tokens)."""
    body = json.dumps({
        "model": inkling.ALIAS,
        "messages": [{"role": "user", "content": PROMPT}],
        "max_tokens": max_tokens,
        "temperature": 0.0,
    }).encode()
    req = urllib.request.Request(
        f"{cfg.base_url}/v1/chat/completions", data=body,
        headers={"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=1800) as r:
        out = json.loads(r.read())
    wall = time.time() - t0
    return wall, out["usage"]["completion_tokens"]


def residency(cfg) -> tuple[int | None, int | None, int | None]:
    st = inkling.probe_status(cfg)
    if st is None:
        return None, None, None
    se = st.get("streamed_experts") or {}
    mem = st.get("memory_actual") or {}
    return se.get("resident"), se.get("experts"), mem.get("current_bytes")


def stop_session(cfg) -> bool:
    """Stop with retries: a mid-load session reports busy until it settles.

    Only success when the listener is really gone (no warm-session reuse).
    """
    for attempt in range(9):
        if sh([INKLING, "stop"]) == 0:
            for _ in range(30):
                if not inkling.port_open(cfg):
                    return True
                time.sleep(1)
            print("  port still open after stop", file=sys.stderr)
        else:
            print(f"  stop refused (attempt {attempt + 1}); retrying in 10 s",
                  file=sys.stderr)
            time.sleep(10)
    return False


def sweep_point(cfg, model: str, budget: str) -> dict | None:
    if not stop_session(cfg):
        print("  stop kept failing; aborting sweep", file=sys.stderr)
        return None
    t_load = time.time()
    if sh([INKLING, "start", "--model", model, "--max-memory", budget]) != 0:
        print(f"  start failed at {budget}", file=sys.stderr)
        return {"model": model, "budget": budget, "error": "start failed",
                "load_s": round(time.time() - t_load, 1)}
    load_s = time.time() - t_load
    res_cold, tot, mem_bytes = residency(cfg)

    wall, _ = generate(cfg, 64)  # warmup
    speeds, tokcounts = [], []
    for _ in range(REPS):
        wall, ctoks = generate(cfg, MAX_TOKENS)
        speeds.append(ctoks / wall)
        tokcounts.append(ctoks)
    res_after, tot2, mem_after = residency(cfg)
    return {
        "model": model, "budget": budget,
        "resident_cold": res_cold, "resident_after": res_after,
        "experts_total": tot or tot2,
        "resident_frac_after": (round(res_after / tot2, 3)
                                if res_after and tot2 else None),
        "tok_s_median": round(statistics.median(speeds), 2),
        "tok_s_all": [round(s, 2) for s in speeds],
        "gen_tokens": statistics.median(tokcounts),
        "memory_gb": round(mem_after / 2**30, 2) if mem_after else None,
        "load_s": round(load_s, 1),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--models", default=",".join(MODELS),
                    help="comma-separated profile keys (default: both)")
    ap.add_argument("--budgets", default=",".join(BUDGETS),
                    help="comma-separated --max-memory values in sweep order")
    args = ap.parse_args()
    models = [m.strip() for m in args.models.split(",") if m.strip()]
    budgets = [b.strip() for b in args.budgets.split(",") if b.strip()]
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cfg = inkling.config_from_env()
    fields = ["model", "budget", "resident_cold", "resident_after",
              "experts_total", "resident_frac_after", "tok_s_median",
              "tok_s_all", "gen_tokens", "memory_gb", "load_s", "error"]
    new_file = not CSV_PATH.exists()
    print(f"# results -> {CSV_PATH}", flush=True)

    try:
        for model in models:
            for budget in budgets:
                print(f"\n=== {model} @ {budget} ===", flush=True)
                t0 = time.time()
                try:
                    row = sweep_point(cfg, model, budget)
                except Exception as e:  # noqa: BLE001
                    row = {"model": model, "budget": budget,
                           "error": f"{type(e).__name__}: {e}"}
                if row is None:
                    break
                row.setdefault("error", None)
                with CSV_PATH.open("a", newline="") as f:
                    w = csv.DictWriter(f, fieldnames=fields)
                    if new_file:
                        w.writeheader()
                        new_file = False
                    w.writerow(row)
                print(f"  {row}  ({(time.time() - t0) / 60:.1f} min)", flush=True)
            else:
                continue
            break  # stop failed mid-model: do not touch the next model
    finally:
        print("\n=== summary ===", flush=True)
        if CSV_PATH.exists():
            rows = list(csv.DictReader(CSV_PATH.open()))
            for r in rows:
                frac = r["resident_frac_after"]
                frac_s = f"{float(frac) * 100:.0f}%" if frac else "?"
                print(f"{r['model']:>8} {r['budget']:>4}  "
                      f"resident={r['resident_after']}/{r['experts_total']} "
                      f"({frac_s})  tok/s={r['tok_s_median']}  "
                      f"mem={r['memory_gb']}GB  err={r['error'] or '-'}",
                      flush=True)
        sh([INKLING, "stop"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
