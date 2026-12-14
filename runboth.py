#!/Users/bulat/Documents/inkling-code/.micromamba/env/bin/python
"""Two-model Python screen: apex-pi vs ud-pi, both served at 14G.

Python questions only, from both suites:
  - benchmarks/coding-20        ids 1,5,9,12,15,19
  - benchmarks/testset2/python  all 15

For each model: stop the managed session, start it with that profile,
run the agentic REPL screen under a per-model runs/ profile label, then
stop. Everything the model does streams to runs/<label>/<suite>/NN-live.log
while a question is in flight; the full transcript lands in the answer file.

Watch:
    tail -f runs/two-model-screen.log
    tail -F "$(ls -t runs/*/*/NN-live.log | head -1)"   # newest live log

Grading (afterwards): run the private/ checkers with the project env python:
    .micromamba/env/bin/python check.py
"""

import argparse
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INKLING = Path.home() / ".local/bin/inkling"
PYTHON = ROOT / ".micromamba/env/bin/python"

MODELS = ["apex-pi", "ud-pi"]
RUNS = [
    ("coding-20", ["--ids", "1,5,9,12,15,19"]),
    ("testset2/python", []),
]


def sh(cmd: list[str]) -> int:
    print(f"\n$ {' '.join(str(c) for c in cmd)}", flush=True)
    return subprocess.run([str(c) for c in cmd]).returncode


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check-tool", action="store_true",
                    help="expose the sanitized PASS/FAIL check tool; "
                         "profile tags gain a -ck suffix (apex-14g-ck)")
    args = ap.parse_args()
    bench_extra = ["--check-tool"] if args.check_tool else []
    suffix = "-ck" if args.check_tool else ""
    started = time.time()
    for model in MODELS:
        tag = model.removesuffix("-pi") + "-14g" + suffix  # apex-14g / ud-14g
        print(f"\n{'=' * 60}\n=== model {model} (profile {tag}) ===\n{'=' * 60}",
              flush=True)
        if sh([INKLING, "stop"]) != 0:
            print("stop failed; aborting", file=sys.stderr)
            return 1
        if sh([INKLING, "start", "--model", model]) != 0:
            print(f"start {model} failed; aborting", file=sys.stderr)
            return 1
        for suite, extra in RUNS:
            print(f"\n=== {model}: {suite} ===", flush=True)
            rc = sh([PYTHON, str(ROOT / "bench.py"),
                     "--agentic", "10", "--repl", "--question-budget", "900",
                     "--profile", tag, "--suite", suite, *extra, *bench_extra])
            if rc != 0:
                # Individual question failures (rounds exhausted etc.) are
                # data, not fatal: record and continue with the screen.
                print(f"bench on {suite} ({model}) exited {rc}; continuing",
                      file=sys.stderr)
    sh([INKLING, "stop"])
    mins = (time.time() - started) / 60
    print(f"\n=== screen complete in {mins:.0f} min ===", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
