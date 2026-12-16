#!/Users/bulat/micromamba/envs/inkling/bin/python
"""Grade submitted testset2/python answers with the private checkers (separate from blind judging)."""

import json
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORK = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from bench import run_check  # noqa: E402


def extract_code(path):
    return path.read_text().split("<!-- answer -->", 1)[1].strip()


def grade_one(arm, qid):
    f = ROOT / "runs" / arm / "testset2/python" / f"{qid:02d}-answer.md"
    if not f.exists():
        return arm, qid, "MISSING"
    code = extract_code(f)
    try:
        result = run_check("testset2/python", qid, code, timeout=300)
    except Exception as e:
        result = f"ERROR ({type(e).__name__}: {e})"
    return arm, qid, result


def main():
    manifest = json.loads((WORK / "manifest.json").read_text())
    arms = manifest["arms"]
    jobs = [(arm, q) for arm in arms for q in range(1, 16)]
    results = {arm: {} for arm in arms}
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(grade_one, arm, q) for arm, q in jobs]
        for fut in as_completed(futs):
            arm, q, res = fut.result()
            results[arm][f"{q:02d}"] = res
            print(f"{arm} q{q:02d}: {res}", flush=True)
    out = WORK / "checker-results.json"
    out.write_text(json.dumps(results, indent=2) + "\n")
    print("wrote", out)


if __name__ == "__main__":
    main()
