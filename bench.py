#!/opt/homebrew/bin/python3
"""Run benchmark questions against a local OpenAI-compatible endpoint.

One isolated request per question: no shared history, no tools, fixed
sampling. Results land in runs/<profile>/<suite>/<id:02d>-answer.md with a
meta comment (wall time, token counts, parameters). Re-runs skip questions
that already have an answer unless --force.

Examples:
    bench.py --suite coding-20 --ids 1,2,3
    bench.py --suite testset2/python --limit 5 --force
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_BASE = "http://127.0.0.1:8090/v1"
DEFAULT_MODEL = "inkling-pi"


def post_chat(base: str, model: str, question: str, max_tokens: int,
              temperature: float, timeout: float) -> dict:
    req = urllib.request.Request(
        f"{base}/chat/completions",
        data=json.dumps({"model": model,
                         "messages": [{"role": "user", "content": question}],
                         "max_tokens": max_tokens,
                         "temperature": temperature}).encode(),
        headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=timeout).read())


def run_question(base: str, model: str, qid: int, question: str,
                 out_dir: Path, max_tokens: int, temperature: float,
                 attempts: int = 3) -> tuple[bool, str]:
    """Returns (ok, note). Retries only transport-level failures."""
    out_file = out_dir / f"{qid:02d}-answer.md"
    last_note = ""
    for attempt in range(1, attempts + 1):
        t0 = time.time()
        try:
            r = post_chat(base, model, question, max_tokens, temperature,
                          timeout=max(300.0, max_tokens / 10.0))
        except (urllib.error.URLError, TimeoutError, ConnectionError,
                json.JSONDecodeError) as e:
            last_note = f"attempt {attempt}: {type(e).__name__}: {e}"
            print(f"    {last_note}", file=sys.stderr)
            time.sleep(5.0 * attempt)
            continue
        wall = time.time() - t0
        m = r["choices"][0]["message"]
        u = r.get("usage", {})
        finish = r["choices"][0].get("finish_reason")
        content = m.get("content") or ""
        reasoning = m.get("reasoning_content") or m.get("reasoning") or ""
        if not content.strip():
            last_note = f"attempt {attempt}: empty content (finish={finish})"
            print(f"    {last_note}", file=sys.stderr)
            time.sleep(5.0 * attempt)
            continue
        header = (f"<!-- profile={model} qid={qid} wall={wall:.1f}s "
                  f"completion_tokens={u.get('completion_tokens')} "
                  f"reasoning_tokens={u.get('completion_tokens_details', {}).get('reasoning_tokens')} "
                  f"finish={finish} max_tokens={max_tokens} temperature={temperature} "
                  f"ts={time.strftime('%Y-%m-%dT%H:%M:%S')} -->\n")
        out_file.write_text(header + "<!-- reasoning trace (not submitted) -->\n"
                            + reasoning + "\n<!-- answer -->\n" + content)
        return True, f"wall={wall:.1f}s tokens={u.get('completion_tokens')} finish={finish}"
    return False, last_note


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--suite", required=True,
                   help="suite directory under benchmarks/, e.g. coding-20")
    p.add_argument("--profile", default=DEFAULT_MODEL,
                   help="label and model id for runs/ (default: inkling-pi)")
    p.add_argument("--base-url", default=DEFAULT_BASE)
    p.add_argument("--ids", help="comma-separated question ids; default all")
    p.add_argument("--limit", type=int, help="only the first N questions")
    p.add_argument("--max-tokens", type=int, default=16384)
    p.add_argument("--temperature", type=float, default=1.0)
    p.add_argument("--force", action="store_true", help="redo existing answers")
    args = p.parse_args(argv[1:])

    suite_dir = ROOT / "benchmarks" / args.suite
    prompts_file = suite_dir / "prompts.jsonl"
    if not prompts_file.is_file():
        print(f"no prompts.jsonl in {suite_dir}", file=sys.stderr)
        return 2
    records = [json.loads(l) for l in prompts_file.read_text().splitlines() if l.strip()]
    if args.ids:
        wanted = {int(x) for x in args.ids.split(",")}
        records = [r for r in records if r["id"] in wanted]
    if args.limit:
        records = records[: args.limit]

    out_dir = ROOT / "runs" / args.profile / args.suite
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"suite={args.suite} profile={args.profile} base={args.base_url} "
          f"questions={len(records)}")
    results: list[tuple[int, bool, str]] = []
    for r in records:
        qid, question = r["id"], r["question"]
        out_file = out_dir / f"{qid:02d}-answer.md"
        if out_file.is_file() and not args.force:
            print(f"[{qid:02d}] skip (exists; --force to redo)")
            results.append((qid, True, "skipped"))
            continue
        print(f"[{qid:02d}] running ({len(question)} chars)...")
        ok, note = run_question(args.base_url, args.profile, qid, question,
                                out_dir, args.max_tokens, args.temperature)
        print(f"[{qid:02d}] {'ok' if ok else 'FAILED'}  {note}")
        results.append((qid, ok, note))

    done = [q for q, ok, _ in results if ok]
    failed = [q for q, ok, _ in results if not ok]
    print(f"\ndone: {len(done)}/{len(results)}  failed ids: {failed or 'none'}")
    print(f"answers in {out_dir}")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
