#!/Users/bulat/Documents/inkling-code/.micromamba/env/bin/python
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
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_BASE = "http://127.0.0.1:8090/v1"
DEFAULT_MODEL = "inkling-pi"

AGENTIC_SYSTEM = (
    "You are solving a standalone numerical coding problem. You have a bash "
    "tool: write scripts to scratch files and execute them to test your "
    "solution (python3/NumPy, Rscript, cc -std=c11 and go are available). "
    "Iterate until you have verified correctness against your own tests. "
    "Then call submit with the complete final solution code that will be "
    "graded. Do not call submit until you have tested the code at least "
    "once.")

TOOLS = [
    {"type": "function", "function": {
        "name": "bash",
        "description": "Run a bash command in the scratch working directory. "
                       "Output (stdout+stderr) is returned, truncated.",
        "parameters": {"type": "object",
                       "properties": {"command": {"type": "string"}},
                       "required": ["command"]}}},
    {"type": "function", "function": {
        "name": "submit",
        "description": "Submit the final complete solution code for grading.",
        "parameters": {"type": "object",
                       "properties": {"code": {"type": "string"}},
                       "required": ["code"]}}},
]


def run_check(suite: str, qid: int, code: str, timeout: float) -> str:
    """Run the suite's checker against submitted code; return 'PASS' or
    'FAIL' only. No expected values, no tracebacks, no diffs. The sandbox
    lives outside the model's scratch directory; the checker only ever
    sees this one submission."""
    import subprocess
    import tempfile

    if suite == "coding-20":
        private = ROOT / "benchmarks" / "coding-20" / "private"
        sub_path, sub_name = f"pilot/{qid:02}.py", "test"
    else:
        private = ROOT / "benchmarks" / suite / "private"
        sub_path, sub_name = f"solutions/q{qid:02d}.py", "case"

    src = (private / "check.py").read_text()
    if suite == "coding-20":
        # strip the module-level test loop (it exercises reference C/Go
        # submissions we do not copy into the sandbox)
        marker = "\nfor i in ["
        if marker in src:
            src = src[:src.index(marker)]

    with tempfile.TemporaryDirectory(prefix="benchcheck-") as d:
        (Path(d) / "check.py").write_text(src)
        out_path = Path(d) / sub_path
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(code)
        runner = f'''
import runpy, sys
ns = runpy.run_path("check.py", run_name="checkmod")
qid = int(sys.argv[1])
try:
    f = ns["test"](qid) if {sub_name!r} == "test" else \\
        dict(ns["CASES"])[qid]()
except Exception:
    print("FAIL")
else:
    print("PASS")
'''
        (Path(d) / "runner.py").write_text(runner)
        try:
            r = subprocess.run(
                [sys.executable, "runner.py", str(qid)], cwd=d,
                capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return "FAIL (check timed out)"
        lines = [l.strip() for l in r.stdout.splitlines() if l.strip()]
        for l in lines:
            if l in ("PASS", "FAIL"):
                return l
        return "FAIL (checker error)"


def post_chat(base: str, model: str, messages: list[dict], max_tokens: int,
              temperature: float, timeout: float,
              tools: list | None = None) -> dict:
    body = {"model": model, "messages": messages,
            "max_tokens": max_tokens, "temperature": temperature}
    if tools:
        body["tools"] = tools
    req = urllib.request.Request(
        f"{base}/chat/completions",
        data=json.dumps(body).encode(),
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
            r = post_chat(base, model,
                          [{"role": "user", "content": question}],
                          max_tokens, temperature,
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


def run_bash(command: str, cwd: Path, timeout: float) -> str:
    try:
        p = subprocess.run(["bash", "-c", command], cwd=cwd, timeout=timeout,
                           capture_output=True, text=True)
        out = (p.stdout + (("\n[stderr]\n" + p.stderr) if p.stderr else "")
               + (f"\n[exit {p.returncode}]" if p.returncode else ""))
    except subprocess.TimeoutExpired:
        out = f"[timeout after {timeout:.0f}s]"
    except Exception as e:  # sandbox-level failure, feed back to the model
        out = f"[execution error] {type(e).__name__}: {e}"
    if len(out) > 6000:  # keep head and tail
        out = out[:4000] + "\n...[truncated]...\n" + out[-1500:]
    return out


class Repl:
    """Stateful interpreter worker (repl_worker.py / repl_worker.R).

    Globals persist across run() calls. On a timeout or crash the worker is
    restarted and the model is told its state is gone.
    """

    def __init__(self, argv: list[str], cwd: Path, timeout: float):
        self.argv, self.cwd, self.timeout = argv, cwd, timeout
        self._executor = ThreadPoolExecutor(max_workers=1)
        self._start()

    def _start(self) -> None:
        self.p = subprocess.Popen(self.argv, stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, cwd=self.cwd,
                                  text=True)

    def _restart(self, note: str) -> str:
        self.kill()
        self._start()
        return f"[{note}; interpreter restarted, all state lost]"

    def run(self, code: str) -> str:
        data = code.encode()
        try:
            self.p.stdin.write(f"{len(data)}\n")
            self.p.stdin.write(code)
            self.p.stdin.flush()
        except (BrokenPipeError, ValueError):
            return self._restart("interpreter died")
        try:
            hdr = self._executor.submit(self.p.stdout.readline).result(
                timeout=self.timeout)
            if not hdr:
                return self._restart("interpreter died")
            n = int(hdr.strip())
            body = self._executor.submit(self.p.stdout.read, n).result(
                timeout=self.timeout)
        except TimeoutError:
            return self._restart(f"timeout after {self.timeout:.0f}s")
        except (ValueError, OSError):
            return self._restart("interpreter died")
        resp = json.loads(body)
        out = resp["stdout"]
        if resp["stderr"]:
            out += ("\n[stderr]\n" + resp["stderr"]) if out else resp["stderr"]
        if resp["status"] == "error":
            out += "\n[error raised]"
        return out if out.strip() else "(no output)"

    def kill(self) -> None:
        if self.p.poll() is None:
            self.p.kill()
            self.p.wait()


def q_language(question: str) -> str:
    """Language tag from the question header, e.g. 'Python · ...' -> 'python'."""
    return question.split("·", 1)[0].strip().lower()


REPL_LANGS = {"python": [sys.executable, str(ROOT / "repl_worker.py")],
              "r": ["Rscript", str(ROOT / "repl_worker.R")]}
REPL_TOOL = {"type": "function", "function": {
    "name": "repl",
    "description": "Evaluate code in a stateful interpreter (python3 or R, "
                   "matching the question's language). Variables, imports and "
                   "loaded data persist between calls within this question. "
                   "Stdout and the value of a final expression are returned.",
    "parameters": {"type": "object",
                   "properties": {"code": {"type": "string"}},
                   "required": ["code"]}}}


def run_question_agentic(base: str, model: str, qid: int, question: str,
                         out_dir: Path, max_tokens: int, temperature: float,
                         max_rounds: int, tool_timeout: float,
                         use_repl: bool = False, budget_s: float = 0.0,
                         check_tool: bool = False,
                         attempts: int = 3) -> tuple[bool, str]:
    """Tool-loop run: bash to test, submit to finish. Returns (ok, note)."""
    out_file = out_dir / f"{qid:02d}-answer.md"
    sandbox = Path(tempfile.mkdtemp(prefix=f"bench-q{qid:02d}-"))
    lang = q_language(question)
    repl = None
    if use_repl and lang in REPL_LANGS:
        tools = [REPL_TOOL, TOOLS[1]]  # repl + submit (no bash)
    else:
        tools = TOOLS  # bash + submit
    if check_tool:
        suite = "/".join(out_dir.relative_to(ROOT / "runs").parts[1:])
        tools = tools + [{
            "type": "function",
            "function": {
                "name": "check",
                "description": "Run the grader on your complete current "
                               "solution code. Returns PASS or FAIL only; "
                               "no further detail is available.",
                "parameters": {"type": "object",
                               "properties": {"code": {"type": "string"}},
                               "required": ["code"]}}}]
    messages = [{"role": "system", "content": AGENTIC_SYSTEM
                 + (" You may also call check with your complete current"
                    " solution code: it reports PASS or FAIL against the"
                    " grader for this question, with no further detail."
                    " Use it to verify before submitting." if check_tool
                    else "")},
                {"role": "user", "content": question}]
    live_file = out_dir / f"{qid:02d}-live.log"
    live_file.write_text("")
    transcript: list[str] = []

    def log(entry: str) -> None:
        transcript.append(entry)
        with live_file.open("a") as fh:
            fh.write(entry + "\n")

    execs = 0
    checks = 0
    total_tokens = 0
    t0 = time.time()
    last_note = ""
    try:
        def _countdown() -> str:
            """Salience for the harness limits the system prompt doesn't state."""
            s = f"\n\n[system: {max_rounds - round_no} of {max_rounds} " \
                f"assistant turns left"
            if budget_s:
                s += f"; {time.time() - t0:.0f} of {budget_s:.0f} s budget used"
            return s + "]"

        warned = escalated = False

        def _nudge(stage: str, frac: float) -> None:
            """User-role budget warning: stronger prompt position than the
            tool-result suffix, injected once per stage. Only the limits
            that actually crossed the stage threshold are reported."""
            turns_used, time_used = round_no - 1, time.time() - t0
            parts = []
            if turns_used >= frac * max_rounds:
                parts.append(f"~{max_rounds - turns_used} turns")
            if budget_s and time_used >= frac * budget_s:
                parts.append(f"~{max(0.0, budget_s - time_used):.0f} s")
            left = " / ".join(parts) + " remain"
            if stage == "warn":
                text = (f"Budget check: {left}. Wrap up testing and move "
                        f"toward calling submit with your complete verified "
                        f"solution.")
            else:
                text = (f"Budget check: {left}. Make submit happen "
                        f"this round: call submit with your complete current "
                        f"solution (a quick final check first is fine, but "
                        f"the round must end in a submit call).")
            log(f"--- nudge ({stage})\n{text}")
            messages.append({"role": "user", "content": text})

        for round_no in range(1, max_rounds + 1):
            if budget_s and time.time() - t0 > budget_s:
                break  # wall budget exhausted: fall back below
            turns_used, time_used = round_no - 1, time.time() - t0
            if not escalated and (turns_used >= 0.8 * max_rounds
                                  or (budget_s and time_used >= 0.8 * budget_s)):
                _nudge("final", 0.8)
                escalated = True
            elif not warned and not escalated and (
                    turns_used >= 0.5 * max_rounds
                    or (budget_s and time_used >= 0.5 * budget_s)):
                _nudge("warn", 0.5)
                warned = True
            try:
                r = post_chat(base, model, messages, max_tokens, temperature,
                              timeout=max(300.0, max_tokens / 10.0), tools=tools)
            except urllib.error.HTTPError as e:
                # hard API rejection (e.g. message-order validation):
                # do not spin; fall back below
                body = e.read().decode(errors="replace")[:300]
                last_note = f"round {round_no}: HTTP {e.code}: {body}"
                print(f"    {last_note}", file=sys.stderr)
                log(f"--- {last_note}")
                break
            except (urllib.error.URLError, TimeoutError, ConnectionError,
                    json.JSONDecodeError) as e:
                last_note = f"round {round_no}: {type(e).__name__}: {e}"
                print(f"    {last_note}", file=sys.stderr)
                time.sleep(5.0)
                continue
            msg = r["choices"][0]["message"]
            u = r.get("usage", {})
            total_tokens += u.get("completion_tokens") or 0
            reasoning = (msg.get("reasoning_content") or msg.get("reasoning")
                         or "")
            if reasoning:
                log(f"--- round {round_no} thinking\n{reasoning[:4000]}")
                transcript.append(f"[round {round_no} thinking]\n{reasoning[:4000]}")
            calls = msg.get("tool_calls") or []
            if not calls:
                content = msg.get("content") or ""
                log(f"--- round {round_no}: no tool call\n{content[:800]}")
                messages.append(msg)
                messages.append({"role": "user", "content":
                                 "If the solution is verified and final, call submit "
                                 "with the complete code. Otherwise keep testing."})
                continue
            messages.append(msg)
            for tc in calls:
                fn = tc.get("function", {})
                name = fn.get("name")
                try:
                    fargs = json.loads(fn.get("arguments") or "{}")
                except json.JSONDecodeError:
                    fargs = {}
                if name == "submit":
                    code = fargs.get("code") or ""
                    if not code.strip():
                        messages.append({"role": "tool", "tool_call_id": tc.get("id"),
                                         "content": "[submit rejected: empty code]"})
                        continue
                    wall = time.time() - t0
                    header = (f"<!-- profile={model} qid={qid} wall={wall:.1f}s "
                              f"completion_tokens={total_tokens} "
                              f"rounds={round_no} execs={execs} "
                              f"checks={checks} mode=agentic "
                              f"repl={'yes' if repl is not None else 'no'} "
                              f"check_tool={'yes' if check_tool else 'no'} "
                              f"max_tokens={max_tokens} temperature={temperature} "
                              f"ts={time.strftime('%Y-%m-%dT%H:%M:%S')} -->\n")
                    body = header + ("<!-- tool transcript (not submitted) -->\n```\n"
                                     + "\n".join(transcript) + "\n```\n<!-- answer -->\n"
                                     + code)
                    out_file.write_text(body)
                    return True, (f"wall={wall:.1f}s tokens={total_tokens} "
                                  f"rounds={round_no} execs={execs} submitted")
                if name == "bash":
                    execs += 1
                    cmd = fargs.get("command") or ""
                    out = run_bash(cmd, sandbox, tool_timeout)
                    log(f"$ {cmd}\n{out}" + _countdown())
                    messages.append({"role": "tool", "tool_call_id": tc.get("id"),
                                     "content": out + _countdown()})
                elif name == "repl":
                    execs += 1
                    code = fargs.get("code") or ""
                    if repl is None:
                        repl = Repl(REPL_LANGS[lang], sandbox, tool_timeout)
                    out = repl.run(code)
                    log(f">>> {code}\n{out}" + _countdown())
                    messages.append({"role": "tool", "tool_call_id": tc.get("id"),
                                     "content": out + _countdown()})
                elif name == "check":
                    checks += 1
                    code = fargs.get("code") or ""
                    if not code.strip():
                        out = "[check rejected: empty code]"
                    else:
                        out = run_check(suite, qid, code, tool_timeout)
                    log(f"--- check #{checks}\n{out}" + _countdown())
                    messages.append({"role": "tool", "tool_call_id": tc.get("id"),
                                     "content": out + _countdown()})
                else:
                    messages.append({"role": "tool", "tool_call_id": tc.get("id"),
                                     "content": f"[unknown tool {name}]"})
        wall = time.time() - t0
        # Rounds exhausted without submit: fall back to the last fenced block
        # in the final assistant message.
        last_content = next((m.get("content") or "" for m in reversed(messages)
                             if m.get("role") == "assistant"), "")
        blocks = re.findall(r"```[a-zA-Z0-9+#]*\n(.*?)```", last_content, re.S)
        if not blocks:
            return False, f"rounds exhausted without submit after {max_rounds} ({execs} execs)"
        header = (f"<!-- profile={model} qid={qid} wall={wall:.1f}s "
                  f"completion_tokens={total_tokens} rounds={max_rounds} execs={execs} "
                  f"mode=agentic fallback=last-block "
                  + (f"budget={budget_s:.0f}s budget_exhausted=yes "
                     if budget_s and wall > budget_s else "")
                  + f"ts={time.strftime('%Y-%m-%dT%H:%M:%S')} -->\n")
        out_file.write_text(header + "<!-- answer (fallback: no submit call) -->\n"
                            + blocks[-1])
        return True, (f"wall={wall:.1f}s tokens={total_tokens} rounds={max_rounds} "
                      f"execs={execs} FALLBACK last-block")
    finally:
        if repl is not None:
            repl.kill()


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--suite", required=True,
                   help="suite directory under benchmarks/, e.g. coding-20")
    p.add_argument("--profile", default=DEFAULT_MODEL,
                   help="label for runs/ (default: inkling-pi)")
    p.add_argument("--model", default=DEFAULT_MODEL,
                   help="model id sent to the endpoint (default: inkling-pi)")
    p.add_argument("--base-url", default=DEFAULT_BASE)
    p.add_argument("--ids", help="comma-separated question ids; default all")
    p.add_argument("--limit", type=int, help="only the first N questions")
    p.add_argument("--max-tokens", type=int, default=16384)
    p.add_argument("--temperature", type=float, default=1.0)
    p.add_argument("--force", action="store_true", help="redo existing answers")
    p.add_argument("--agentic", type=int, metavar="ROUNDS", default=0,
                   help="tool-loop mode: bash to test, submit to finish, "
                        "max ROUNDS assistant turns (0 = single-shot)")
    p.add_argument("--repl", action="store_true",
                   help="agentic mode: use a stateful python/R REPL for "
                        "questions in those languages (bash for C/Go)")
    p.add_argument("--tool-timeout", type=float, default=60.0,
                   help="per-command timeout in agentic mode (default 60 s)")
    p.add_argument("--check-tool", action="store_true",
                   help="agentic mode: expose a sanitized check tool that "
                        "runs the suite checker on submitted code and "
                        "returns PASS/FAIL only (no expected values)")
    p.add_argument("--question-budget", type=float, default=0.0, metavar="SEC",
                   help="agentic mode: wall-clock cap per question; when "
                        "exceeded, submit the best answer via fallback "
                        "(0 = no cap)")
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
        if args.agentic:
            ok, note = run_question_agentic(args.base_url, args.model, qid,
                                            question, out_dir, args.max_tokens,
                                            args.temperature, args.agentic,
                                            args.tool_timeout,
                                            use_repl=args.repl,
                                            budget_s=args.question_budget,
                                            check_tool=args.check_tool)
        else:
            ok, note = run_question(args.base_url, args.model, qid, question,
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
