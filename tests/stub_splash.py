#!/usr/bin/env python3
"""Stub Splash child for inkling.py session tests.

Serves the subset of the Splash 1.8.1 status schema the controller reads, and
exits on SIGTERM like the real engine. Behavior is shaped by flags so tests can
simulate late readiness, crashes after readiness, busy states, weight release,
recovery, and identity mismatches.
"""

import argparse
import json
import os
import signal
import sys
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--port", type=int, required=True)
    p.add_argument("--ready-after", type=float, default=0.0)
    p.add_argument("--crash-after", type=float, default=0.0,
                   help="exit nonzero this many seconds after becoming ready")
    p.add_argument("--model", default="IsValorum/Inkling-2-Mini-pi-adapted-APEX-I-NanoPlus-V2.1-GGUF")
    p.add_argument("--context", type=int, default=65521)
    p.add_argument("--instance-pid", type=int, default=os.getpid())
    p.add_argument("--busy", action="store_true", help="report scheduler.decoding=1")
    p.add_argument("--stale", action="store_true")
    p.add_argument("--recovering", action="store_true")
    p.add_argument("--recovering-for", type=float, default=0.0,
                   help="report transport.recovering for this many seconds after start")
    p.add_argument("--released", action="store_true")
    args = p.parse_args()

    started = time.time()
    instance_id = uuid.uuid4().hex[:24]
    crash_at = started + args.ready_after + args.crash_after if args.crash_after else None

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):  # silence request logging
            pass

        def do_GET(self):
            if self.path == "/health":
                self._send(200, {"ok": True})
            elif self.path == "/status":
                self._send(200, self.status())
            else:
                self._send(404, {})

        def _send(self, code, obj):
            body = json.dumps(obj).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def status(self):
            age = time.time() - started
            ready = age >= args.ready_after
            recovering = args.recovering or age < args.recovering_for
            return {
                "schema_version": 8,
                "ready": ready,
                "maximum_context_tokens": args.context,
                "admission": {"waiting": 0, "restoring": 0, "draining": False,
                              "suspended": 0, "waiting_memory": 0,
                              "waiting_concurrency": 0},
                "scheduler": {"queued": 1 if args.busy else 0,
                              "decoding": 1 if args.busy else 0,
                              "prefilling": 0},
                "frontend": {"active": 0, "waiting": 0},
                "http": {"requests": {"active": 0}},
                "transport": {"ready": ready, "recovering": recovering,
                              "status_stale": args.stale, "restarts": 0},
                "weights": {"released": args.released and ready, "restoring": False,
                            "idle_release_seconds": 600},
                "streamed_experts": {"resident": 2481, "experts": 3072},
                "memory_actual": {"current_bytes": 12_157_501_440},
                "capabilities": {"max_context_tokens": args.context},
                "app_pid": int(os.environ.get("SPLASH_APP_PID") or 0),
                "instance": {"id": instance_id, "pid": args.instance_pid,
                             "model": args.model, "port": args.port,
                             "started_at": started},
            }

    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()

    stopping = threading.Event()

    def on_term(signum, frame):
        stopping.set()

    signal.signal(signal.SIGTERM, on_term)
    signal.signal(signal.SIGINT, on_term)

    while not stopping.is_set():
        if crash_at is not None and time.time() >= crash_at:
            server.shutdown()
            return 7  # unexpected exit after readiness
        time.sleep(0.1)
    time.sleep(0.2)  # brief drain, like the real engine
    server.shutdown()
    return 0


if __name__ == "__main__":
    sys.exit(main())
