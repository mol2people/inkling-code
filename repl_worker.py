"""Stateful Python REPL worker for bench.py --agentic --repl.

Length-prefixed framing on stdin/stdout: one request is
    <byte-length of code>\n<code bytes>
one response is
    <byte-length of response>\n<response bytes (JSON)>
State (globals) persists across requests within one interpreter lifetime.
User code runs in a dedicated globals dict, so it cannot clobber the
worker's own module state. A final expression statement is echoed, REPL-style.
"""
import ast
import contextlib
import io
import json
import sys
import traceback

G = {"__name__": "__repl__"}


def send(obj: dict) -> None:
    b = json.dumps(obj).encode()
    sys.stdout.buffer.write(f"{len(b)}\n".encode() + b)
    sys.stdout.buffer.flush()


def run(code: str) -> tuple[str, str, str]:
    sio_out, sio_err = io.StringIO(), io.StringIO()
    status = "ok"
    try:
        tree = ast.parse(code)
        with contextlib.redirect_stdout(sio_out), \
                contextlib.redirect_stderr(sio_err):
            if tree.body and isinstance(tree.body[-1], ast.Expr):
                *head, last = tree.body
                if head:
                    exec(compile(ast.Module(body=head, type_ignores=[]),
                                 "<repl>", "exec"), G)
                v = eval(compile(ast.Expression(last.value),
                                 "<repl>", "eval"), G)
                if v is not None:
                    sio_out.write(repr(v) + "\n")
            else:
                exec(compile(tree, "<repl>", "exec"), G)
    except BaseException:
        status = "error"
        sio_err.write(traceback.format_exc(limit=4))
    return status, sio_out.getvalue(), sio_err.getvalue()


def main() -> None:
    stdin = sys.stdin.buffer
    while True:
        hdr = stdin.readline()
        if not hdr:
            return
        n = int(hdr.strip())
        code = stdin.read(n).decode()
        status, out, err = run(code)
        send({"status": status, "stdout": out, "stderr": err})


if __name__ == "__main__":
    main()
