#!/opt/homebrew/bin/python3
"""inkling-code controller: recipe validation, probes and one managed coding session.

Manages exactly one Splash session (label ml.bulat.splash-inkling, port 8090)
serving the Pi-adapted APEX NanoPlus GGUF for Pi coding sessions. GemmaChat and
foreground llama-server runs are independent and are never signalled.

Commands:
    inkling start    Reuse a healthy matching session, else validate artifacts,
                     bootstrap the LaunchAgent and wait for readiness.
    inkling status   Read-only snapshot. Never generates tokens or warms the model.
    inkling stop     Refuse a busy session; otherwise boot out the job and wait
                     for its processes and listener to disappear.
    (private) supervise  LaunchAgent entry point. Runs Splash in the foreground
                     under the restart policy.

Runtime state lives in ~/Library/Application Support/inkling-code/, per-launch
logs in ~/Library/Logs/inkling-code/. Start and stop are serialized with a
local file lock.

Environment overrides (used by the test suite and launchd integration tests):
    INKLING_PORT, INKLING_LABEL, INKLING_PLIST, INKLING_APP_SUPPORT,
    INKLING_LOGS_DIR, INKLING_USE_LAUNCHD (=0 runs the supervisor as a plain
    child of `start`), INKLING_STUB_COMMAND (JSON argv replacing the Splash
    command).
"""

from __future__ import annotations

import contextlib
import fcntl
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

# --- recipe -------------------------------------------------------------------

MODELS: dict[str, dict] = {
    "apex-pi": {
        "id": "IsValorum/Inkling-2-Mini-pi-adapted-APEX-I-NanoPlus-V2.1-GGUF",
        "path": Path.home() / "models/Inkling-pi-adapted-NanoPlus/"
                           "Inkling-2-Mini-pi-adapted-APEX-I-NanoPlus-V2.1.gguf",
        "size": 10_981_551_616,
        "sha256": "e77592c42e15c682d1a738cb2c50a1a2ff629fa8c7b1ff2e34db1d6f9918fe2b",
        "max_memory": "14G",
    },
    "ud-pi": {
        "id": "metazero/Inkling-2-Mini-pi-adapted-GGUF",
        "path": Path.home() / "models/Inkling-pi-adapted-UD/"
                           "Inkling-2-Mini-pi-adapted-UD-IQ3_XXS.gguf",
        "size": 11_707_400_128,
        "sha256": "b33d0c024ed26eade781435136b4c7883286c395b472e4f2b89f268f60575264",
        "max_memory": "14G",
    },
}
DEFAULT_MODEL = "apex-pi"

DRAFT_DIR = Path.home() / ".cache/huggingface/hub/models--incoai--Inkling-2-Mini-DFlash2/snapshots/4f9088ea66c21f2b99ed657d1941c306b03e84d2"
SPLASH_BIN = Path("/opt/homebrew/bin/splash")
CONTEXT_TOKENS = 65_521
ALIAS = "inkling-pi"

LABEL = "ml.bulat.splash-inkling"
PORT = 8090
READY_DEADLINE_S = 120.0
STOP_DEADLINE_S = 90.0
DRAIN_S = 30.0
RETRY_WINDOW_S = 300.0
MAX_RETRIES = 2
PROBE_TIMEOUT_S = 5.0

SCRIPT_DIR = Path(__file__).resolve().parent


class InklingError(Exception):
    """Fatal, user-facing error."""


@dataclass
class Config:
    port: int = PORT
    label: str = LABEL
    plist: Path = SCRIPT_DIR / "ml.bulat.splash-inkling.plist"
    app_support: Path = Path.home() / "Library/Application Support/inkling-code"
    logs_dir: Path = Path.home() / "Library/Logs/inkling-code"
    use_launchd: bool = True
    ready_deadline_s: float = READY_DEADLINE_S
    stop_deadline_s: float = STOP_DEADLINE_S
    drain_s: float = DRAIN_S
    retry_window_s: float = RETRY_WINDOW_S
    max_retries: int = MAX_RETRIES
    stub_command: list[str] | None = None  # test override for the child command
    model: str = DEFAULT_MODEL             # recipe profile key (MODELS)
    model_explicit: bool = False           # --model given on the command line
    max_memory: str | None = None          # --max-memory override (e.g. "13G")
    max_memory_explicit: bool = False

    @property
    def base_url(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    @property
    def state_file(self) -> Path:
        return self.app_support / "session.json"

    @property
    def lock_file(self) -> Path:
        return self.app_support / "session.lock"


def config_from_env() -> Config:
    env = os.environ
    return Config(
        port=int(env.get("INKLING_PORT", PORT)),
        label=env.get("INKLING_LABEL", LABEL),
        plist=Path(env.get("INKLING_PLIST", SCRIPT_DIR / "ml.bulat.splash-inkling.plist")),
        app_support=Path(env.get("INKLING_APP_SUPPORT", Path.home() / "Library/Application Support/inkling-code")),
        logs_dir=Path(env.get("INKLING_LOGS_DIR", Path.home() / "Library/Logs/inkling-code")),
        use_launchd=env.get("INKLING_USE_LAUNCHD", "1") != "0",
        ready_deadline_s=float(env.get("INKLING_READY_DEADLINE_S", READY_DEADLINE_S)),
        stop_deadline_s=float(env.get("INKLING_STOP_DEADLINE_S", STOP_DEADLINE_S)),
        drain_s=float(env.get("INKLING_DRAIN_S", DRAIN_S)),
        retry_window_s=float(env.get("INKLING_RETRY_WINDOW_S", RETRY_WINDOW_S)),
        stub_command=json.loads(env["INKLING_STUB_COMMAND"]) if "INKLING_STUB_COMMAND" in env else None,
        model=env.get("INKLING_MODEL", DEFAULT_MODEL),
    )


def model_key_of(cfg: Config, state: dict | None = None) -> str:
    """Resolve the recipe profile: state record wins, then config."""
    if state and state.get("model") in MODELS:
        return state["model"]
    return cfg.model if cfg.model in MODELS else DEFAULT_MODEL


# --- recipe -------------------------------------------------------------------

def splash_command(model_key: str = DEFAULT_MODEL,
                   max_memory: str | None = None) -> list[str]:
    """The resolved recipe for the selected profile.

    max_memory overrides the profile's registry value (used by the
    memory-vs-streaming sweep); None keeps the registered budget.
    """
    m = MODELS[model_key]
    return [
        str(SPLASH_BIN), "serve",
        "--model", m["id"],
        "--model-dir", str(m["path"]),
        "--draft-model", str(DRAFT_DIR),
        "--served-model-name", ALIAS, "--announce-served-name",
        "--language-only", "--offline", "--no-webui",
        "--host", "127.0.0.1", "--port", "8090",
        "--max-memory", max_memory or m["max_memory"],
        "--max-context", str(CONTEXT_TOKENS),
        "--idle-release", "10m", "--max-concurrent-requests", "1",
        "--max-cache-disk", "auto",
    ]


def validate_recipe(model_key: str = DEFAULT_MODEL) -> dict:
    """Check artifacts exist and the GGUF matches the pinned size and digest.

    The digest is streamed once and cached per profile; the cache is skipped
    whenever path, inode, size or mtime changes.
    """
    import hashlib

    m = MODELS[model_key]
    model_path: Path = m["path"]
    if not SPLASH_BIN.exists():
        raise InklingError(f"missing engine: {SPLASH_BIN}")
    for p in (DRAFT_DIR / "config.json", DRAFT_DIR / "model.safetensors"):
        if not (p.is_file() and os.access(p, os.R_OK)):
            raise InklingError(f"missing or unreadable draft file: {p}")
    if not model_path.is_file():
        raise InklingError(f"missing model: {model_path}")
    st = model_path.stat()
    if st.st_size != m["size"]:
        raise InklingError(f"unexpected size for {model_path}: {st.st_size} != {m['size']}")
    cache = _state_dir() / f"gguf-digest-{model_key}.json"
    stat_key = f"{st.st_dev}:{st.st_ino}:{st.st_size}:{st.st_mtime_ns}"
    if cache.is_file():
        with contextlib.suppress(Exception):
            if json.loads(cache.read_text())["stat"] == stat_key:
                return {"model_id": m["id"], "model_path": str(model_path),
                        "size": st.st_size, "stat": stat_key,
                        "sha256": json.loads(cache.read_text())["sha256"]}
    h = hashlib.sha256()
    with model_path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 24), b""):
            h.update(chunk)
            st2 = model_path.stat()
            if (st2.st_dev, st2.st_ino, st2.st_size) != (st.st_dev, st.st_ino, st.st_size):
                raise InklingError("model file changed during hashing")
    digest = h.hexdigest()
    if digest != m["sha256"]:
        raise InklingError(f"digest mismatch: {digest} != {m['sha256']}")
    cache.write_text(json.dumps({"stat": stat_key, "sha256": digest}))
    return {"model_id": m["id"], "model_path": str(model_path),
            "size": st.st_size, "stat": stat_key, "sha256": digest}


def recipe_hash(model_key: str = DEFAULT_MODEL,
                max_memory: str | None = None) -> str:
    import hashlib
    cmd = splash_command(model_key, max_memory)
    return hashlib.sha256(json.dumps(cmd).encode()).hexdigest()[:16]


# --- state --------------------------------------------------------------------

def _state_dir() -> Path:
    return _CFG.app_support


def read_state(cfg: Config) -> dict | None:
    try:
        return json.loads((cfg.state_file).read_text())
    except FileNotFoundError:
        return None
    except Exception:
        return None  # corrupt state counts as absent; start rewrites it


def write_state(cfg: Config, **updates) -> dict:
    cfg.app_support.mkdir(parents=True, exist_ok=True)
    state = read_state(cfg) or {}
    state.update(updates)
    state["updated_at"] = time.time()
    tmp = cfg.state_file.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=2))
    tmp.replace(cfg.state_file)
    return state


def clear_state(cfg: Config) -> None:
    with contextlib.suppress(FileNotFoundError):
        cfg.state_file.unlink()


@contextlib.contextmanager
def session_lock(cfg: Config):
    """Serialize this project's start and stop operations."""
    cfg.app_support.mkdir(parents=True, exist_ok=True)
    with cfg.lock_file.open("w") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)


# --- probes (read-only, shared by start/status/stop) ---------------------------

def http_json(url: str, timeout: float = PROBE_TIMEOUT_S) -> dict:
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())


def probe_status(cfg: Config) -> dict | None:
    """GET /status, or None if the endpoint does not answer. Never generates."""
    try:
        return http_json(f"{cfg.base_url}/status", timeout=PROBE_TIMEOUT_S)
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError):
        return None


def port_open(cfg: Config) -> bool:
    with socket.socket() as s:
        s.settimeout(1.0)
        return s.connect_ex(("127.0.0.1", cfg.port)) == 0


def busy_reason(status: dict) -> str | None:
    """Queued work, active requests, recovery or weight restoration => busy.

    Missing activity sections are treated as unknown, which refuses a stop;
    absence of data never counts as idle.
    """
    t = status.get("transport") or {}
    if t.get("status_stale"):
        return "status stale (activity cannot be established)"
    required = ("transport", "weights", "admission", "scheduler", "frontend", "http")
    missing = [k for k in required
               if not isinstance(status.get(k), dict)
               or (k == "http" and not isinstance(status["http"].get("requests"), dict))]
    if missing:
        return f"missing activity data: {', '.join(missing)}"
    if t.get("recovering"):
        return "transport recovering"
    w = status.get("weights") or {}
    if w.get("restoring"):
        return "weights restoring"
    a = status.get("admission") or {}
    for key in ("waiting", "waiting_memory", "waiting_concurrency", "restoring", "suspended"):
        if a.get(key):
            return f"admission.{key}={a[key]}"
    if a.get("draining"):
        return "admission.draining"
    s = status.get("scheduler") or {}
    for key in ("queued", "prefilling", "decoding"):
        if s.get(key):
            return f"scheduler.{key}={s[key]}"
    f = status.get("frontend") or {}
    for key in ("active", "waiting"):
        if f.get(key):
            return f"frontend.{key}={f[key]}"
    h = (status.get("http") or {}).get("requests") or {}
    if h.get("active"):
        return f"http.requests.active={h['active']}"
    return None


def phase_of(status: dict) -> str:
    w = status.get("weights") or {}
    t = status.get("transport") or {}
    if t.get("recovering"):
        return "recovering"
    if w.get("restoring"):
        return "restoring"
    if w.get("released"):
        return "idle-released"
    if status.get("ready"):
        return "ready"
    return "starting"


def owned_and_healthy(cfg: Config, state: dict, status: dict,
                      require_recipe: bool = True) -> str | None:
    """Return a rejection reason unless the listener is our managed session
    with the expected recipe, verified by PID correlation.

    require_recipe=False relaxes the recipe check: stop must be able to
    remove a session whose recipe has drifted since launch (that drift is
    a reason to stop and relaunch, never a reason to be stuck with it).
    """
    inst = status.get("instance") or {}
    if not state.get("splash_pid"):
        return "state has no recorded pid"
    if not _pid_alive(state["splash_pid"]):
        return "recorded splash pid is not alive"
    if inst.get("pid") != state["splash_pid"]:
        return f"instance.pid={inst.get('pid')} != recorded {state['splash_pid']}"
    if state.get("instance_id") and inst.get("id") != state["instance_id"] and state.get("phase") == "ready":
        return "instance.id changed since readiness"
    if inst.get("model") != MODELS[model_key_of(cfg, state)]["id"]:
        return f"instance.model={inst.get('model')!r}"
    caps = status.get("capabilities", {})
    if caps.get("max_context_tokens") != CONTEXT_TOKENS:
        return f"max_context_tokens={caps.get('max_context_tokens')} != {CONTEXT_TOKENS}"
    if state.get("recipe_hash") != recipe_hash(model_key_of(cfg, state),
                                               state.get("max_memory")) and require_recipe:
        return "recipe changed since launch"
    return None


def _pid_alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
        return True
    except (ProcessLookupError, PermissionError):
        return False


# --- launchd -------------------------------------------------------------------

def gui_domain() -> str:
    return f"gui/{os.getuid()}"


def job_bootstrapped(cfg: Config) -> bool:
    r = subprocess.run(["/bin/launchctl", "print", f"{gui_domain()}/{cfg.label}"],
                       capture_output=True, text=True)
    return r.returncode == 0


def launchd_bootstrap(cfg: Config) -> None:
    r = subprocess.run(["/bin/launchctl", "bootstrap", gui_domain(), str(cfg.plist)],
                       capture_output=True, text=True)
    if r.returncode != 0 and "already bootstrapped" not in (r.stderr + r.stdout):
        raise InklingError(f"launchctl bootstrap failed: {r.stderr.strip() or r.stdout.strip()}")


def launchd_bootout(cfg: Config) -> None:
    subprocess.run(["/bin/launchctl", "bootout", f"{gui_domain()}/{cfg.label}"],
                   capture_output=True, text=True, timeout=STOP_DEADLINE_S)


def launchd_kickstart(cfg: Config) -> None:
    r = subprocess.run(["/bin/launchctl", "kickstart", "-k", f"{gui_domain()}/{cfg.label}"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise InklingError(f"launchctl kickstart failed: {r.stderr.strip()}")


# --- commands ------------------------------------------------------------------

_CFG: Config = config_from_env()


def cmd_start(cfg: Config) -> int:
    with session_lock(cfg):
        status = probe_status(cfg)
        state = read_state(cfg)

        if status is None and port_open(cfg):
            # A listener is present but /status did not answer: ownership and
            # activity cannot be established. Never touch it.
            print(f"REJECT: listener on port {cfg.port} did not answer /status; "
                  f"identity and activity cannot be established. Not touched.",
                  file=sys.stderr)
            return 2

        if status is not None:
            if state is None:
                print(f"REJECT: an unrelated listener is on port {cfg.port} "
                      f"and no managed session is recorded. Not signalled.", file=sys.stderr)
                return 2
            reason = owned_and_healthy(cfg, state, status)
            if reason:
                print(f"REJECT: port {cfg.port} is held by a listener that is not a "
                      f"healthy matching managed session: {reason}", file=sys.stderr)
                return 2
            if cfg.model_explicit and state.get("model") != cfg.model:
                print(f"REJECT: managed session is running model {state.get('model')!r}; "
                      f"--model {cfg.model} requires `inkling stop` first.", file=sys.stderr)
                return 2
            if cfg.max_memory_explicit and state.get("max_memory") != cfg.max_memory:
                print(f"REJECT: managed session runs --max-memory {state.get('max_memory') or '(profile default)'}; "
                      f"--max-memory {cfg.max_memory} requires `inkling stop` first.", file=sys.stderr)
                return 2
            if busy_reason(status):
                print(f"REUSE-DENIED: managed session is busy: {busy_reason(status)}", file=sys.stderr)
                return 2
            if phase_of(status) in ("ready", "idle-released"):
                print(f"REUSED: {phase_of(status)} pid={state['splash_pid']} "
                      f"instance={state.get('instance_id', '?')[:12]}")
                return 0
            # Owned but not yet ready: fall through and wait for readiness
            # instead of spawning a second supervisor.
            spawned = False
        else:
            spawned = True

        if spawned:
            # Port is free. Clean up an inactive registration before starting.
            if state is not None and state.get("phase") in ("stopping", "failed"):
                clear_state(cfg)
                state = None

            if cfg.stub_command is None:  # stub mode skips the real artifact check
                try:
                    validate_recipe(cfg.model)
                except InklingError as e:
                    print(f"PREFLIGHT FAILED: {e}", file=sys.stderr)
                    return 1
            # Record the selected profile before bootstrap: the supervisor runs
            # under launchd and cannot inherit this process's environment.
            write_state(cfg, model=cfg.model, max_memory=cfg.max_memory)

            if cfg.use_launchd:
                if job_bootstrapped(cfg):
                    # A booted-out or dead registration must not be reused blindly.
                    launchd_bootout(cfg)
                    time.sleep(1)
                launchd_bootstrap(cfg)
                print(f"bootstrapped {cfg.label} in {gui_domain()}")
            else:
                _spawn_supervisor_plain(cfg)
                print("started supervisor as plain child (launchd disabled)")

        deadline = time.monotonic() + cfg.ready_deadline_s + 15.0  # outlives the supervisor's own deadline
        while time.monotonic() < deadline:
            time.sleep(2.0)
            state = read_state(cfg)
            status = probe_status(cfg)
            if state and state.get("phase") == "failed":
                print(f"START FAILED: {state.get('last_error', 'supervisor reported failure')}",
                      file=sys.stderr)
                _cleanup_failed(cfg)
                return 1
            if status is not None and state:
                reason = owned_and_healthy(cfg, state, status)
                if reason is None and phase_of(status) in ("ready", "idle-released"):
                    print(f"READY: pid={state['splash_pid']} "
                          f"instance={state.get('instance_id', '?')[:12]} "
                          f"log={state.get('log_path', '?')}")
                    return 0
        print(f"START TIMEOUT: not ready after {cfg.ready_deadline_s + 15.0:.0f}s", file=sys.stderr)
        _cleanup_failed(cfg)
        return 1


def _spawn_supervisor_plain(cfg: Config) -> None:
    cfg.logs_dir.mkdir(parents=True, exist_ok=True)
    log = cfg.logs_dir / "supervisor.log"
    with log.open("ab") as f:
        subprocess.Popen([sys.executable, str(SCRIPT_DIR / "inkling.py"), "supervise"],
                         stdout=f, stderr=f, stdin=subprocess.DEVNULL,
                         start_new_session=True)


def _cleanup_failed(cfg: Config) -> None:
    """Remove a failed session's registration and wait for the port to clear."""
    state = read_state(cfg)
    if cfg.use_launchd:
        with contextlib.suppress(Exception):
            launchd_bootout(cfg)
    else:
        supervisor_pid = (state or {}).get("supervisor_pid")
        if supervisor_pid and _pid_alive(supervisor_pid):
            with contextlib.suppress(ProcessLookupError):
                os.kill(supervisor_pid, signal.SIGTERM)
    deadline = time.monotonic() + cfg.stop_deadline_s
    while time.monotonic() < deadline:
        sup_gone = not ((state or {}).get("supervisor_pid")
                        and _pid_alive(state["supervisor_pid"]))
        if not port_open(cfg) and sup_gone:
            break
        time.sleep(1.0)
    clear_state(cfg)


def cmd_status(cfg: Config) -> int:
    state = read_state(cfg)
    status = probe_status(cfg)
    out: dict = {"port": cfg.port, "label": cfg.label}

    if status is None and state is None:
        out.update(phase="stopped")
        print(json.dumps(out, indent=2))
        return 0
    if status is None and state is not None:
        if state.get("phase") == "failed":
            out.update(phase="failed", last_error=state.get("last_error"),
                       log_path=state.get("log_path"))
            print(json.dumps(out, indent=2))
            return 0
        if state.get("splash_pid") and _pid_alive(state["splash_pid"]):
            out.update(phase="starting", splash_pid=state["splash_pid"],
                       log_path=state.get("log_path"))
        else:
            out.update(phase="stopped",
                       note="state present but no listener and no live process")
        print(json.dumps(out, indent=2))
        return 0
    if status is not None and state is None:
        out.update(phase="foreign-listener",
                   note="listener on port with no managed session recorded",
                   instance=status.get("instance"))
        print(json.dumps(out, indent=2))
        return 0

    reason = owned_and_healthy(cfg, state, status)
    inst = status.get("instance") or {}
    w = status.get("weights") or {}
    se = status.get("streamed_experts") or {}
    out.update(
        phase=phase_of(status) if reason is None else "unowned",
        ownership_error=reason,
        splash_pid=state.get("splash_pid"),
        instance_id=inst.get("id"),
        model=inst.get("model"),
        context=status.get("maximum_context_tokens"),
        weights_released=w.get("released"),
        experts_resident=se.get("resident"),
        experts_total=se.get("experts"),
        memory_current_bytes=(status.get("memory_actual") or {}).get("current_bytes"),
        busy=busy_reason(status),
        log_path=state.get("log_path"),
        last_error=state.get("last_error"),
    )
    print(json.dumps(out, indent=2))
    return 0


def cmd_stop(cfg: Config) -> int:
    with session_lock(cfg):
        state = read_state(cfg)
        status = probe_status(cfg)

        if state is None:
            if status is None:
                print("STOPPED: session already absent")
                return 0
            print("REFUSED: listener on port is not a managed session. Not signalled.",
                  file=sys.stderr)
            return 2

        supervisor_pid = state.get("supervisor_pid")
        sup_alive = bool(supervisor_pid and _pid_alive(supervisor_pid))

        if status is None and not sup_alive:
            # No listener and no live supervisor: registration is stale.
            clear_state(cfg)
            print("STOPPED: removed stale registration (no listener, no supervisor)")
            return 0

        if status is not None:
            reason = owned_and_healthy(cfg, state, status, require_recipe=False)
            if reason:
                print(f"REFUSED: listener is not a healthy managed session: {reason}. Not signalled.",
                      file=sys.stderr)
                return 2
            busy = busy_reason(status)
            if busy:
                print(f"BUSY: refusing stop ({busy}); retry when idle.", file=sys.stderr)
                return 2
        # status None but supervisor alive: the child is down or restarting.
        # Stopping must still go through the supervisor so a pending retry
        # cannot respawn Splash after we report success.

        # Intentional stop: disable supervisor retries, then boot out.
        write_state(cfg, phase="stopping", stop_requested=True)

        if cfg.use_launchd:
            try:
                launchd_bootout(cfg)
            except Exception as e:
                print(f"bootout error: {e}", file=sys.stderr)
        elif sup_alive:
            os.kill(supervisor_pid, signal.SIGTERM)

        deadline = time.monotonic() + cfg.stop_deadline_s
        while time.monotonic() < deadline:
            splash_gone = not (state.get("splash_pid") and _pid_alive(state["splash_pid"]))
            sup_gone = not (supervisor_pid and _pid_alive(supervisor_pid))
            port_gone = not port_open(cfg)
            if splash_gone and port_gone and sup_gone:
                if _workers_present(cfg):
                    print("STOP INCOMPLETE: managed workers still alive", file=sys.stderr)
                    return 1
                clear_state(cfg)
                print("STOPPED: job booted out, workers exited, port free")
                return 0
            time.sleep(1.0)
        print(f"STOP TIMEOUT: session did not fully exit within {cfg.stop_deadline_s:.0f}s",
              file=sys.stderr)
        return 1


def _workers_present(cfg: Config) -> bool:
    """Any process still referencing a managed model path or the stub marker."""
    if shutil.which("pgrep") is None:
        return False
    patterns = [m["path"] for m in MODELS.values()] + ["stub_splash"]
    for pattern in patterns:
        r = subprocess.run(["/usr/bin/pgrep", "-f", str(pattern)], capture_output=True, text=True)
        for pid in r.stdout.split():
            if pid.isdigit() and int(pid) != os.getpid():
                return True
    return False


# --- supervisor (LaunchAgent entry point) ---------------------------------------

def supervise(cfg: Config) -> int:
    stop_requested = False
    child: subprocess.Popen | None = None

    def on_term(signum, frame):
        nonlocal stop_requested
        stop_requested = True
        if child is not None and child.poll() is None:
            child.send_signal(signal.SIGTERM)  # forward exactly once

    signal.signal(signal.SIGTERM, on_term)
    signal.signal(signal.SIGINT, on_term)

    cfg.app_support.mkdir(parents=True, exist_ok=True)
    cfg.logs_dir.mkdir(parents=True, exist_ok=True)

    # Profile selection: recorded by cmd_start before bootstrap (launchd
    # cannot pass environment); fall back to this process's config.
    state = read_state(cfg)
    model_key = model_key_of(cfg, state)
    max_memory = state.get("max_memory") if state else None
    if max_memory is not None and not MAX_MEMORY_RE.match(max_memory):
        max_memory = None  # corrupt state: fall back to the profile default

    # Preflight: failures end the session immediately, no retries.
    if cfg.stub_command is None:
        try:
            validate_recipe(model_key)
        except InklingError as e:
            write_state(cfg, phase="failed", last_error=f"preflight: {e}")
            print(f"supervisor preflight failed: {e}", file=sys.stderr)
            return 1
    if port_open(cfg):
        write_state(cfg, phase="failed", last_error="port occupied at supervisor start")
        print("supervisor preflight failed: port occupied", file=sys.stderr)
        return 1

    write_state(cfg, phase="starting", supervisor_pid=os.getpid(),
                model=model_key, recipe_hash=recipe_hash(model_key, max_memory),
                stop_requested=False, retries=[], last_error=None)
    print(f"supervisor {os.getpid()} preflight ok "
          f"(model={model_key}, max_memory={max_memory or 'profile default'})", flush=True)

    retries: list[float] = []
    while True:
        if stop_requested:
            write_state(cfg, phase="stopped")
            return 0
        cmd = cfg.stub_command or splash_command(model_key, max_memory)
        if cfg.stub_command is None and str(cfg.port) not in cmd:
            raise InklingError("recipe port does not match configured port")
        attempt = len(retries) + 1
        log_path = cfg.logs_dir / f"splash-{time.strftime('%Y%m%d-%H%M%S')}-{attempt}.log"
        log = log_path.open("ab")
        env = dict(os.environ, SPLASH_APP_PID=str(os.getpid()))
        child = subprocess.Popen(cmd, stdout=log, stderr=log, stdin=subprocess.DEVNULL,
                                 env=env)
        write_state(cfg, splash_pid=child.pid, log_path=str(log_path), phase="starting")
        print(f"launched child {child.pid} (attempt {attempt}), log {log_path}", flush=True)

        # Readiness: fresh deadline per attempt.
        deadline = time.monotonic() + cfg.ready_deadline_s
        ready = False
        while time.monotonic() < deadline:
            if stop_requested:
                break
            if child.poll() is not None:
                break  # died before readiness: no retry (failed initial launch)
            status = probe_status(cfg)
            if status is not None and status.get("ready"):
                inst = status.get("instance") or {}
                if inst.get("pid") == child.pid and inst.get("model") == MODELS[model_key]["id"] \
                        and status.get("capabilities", {}).get("max_context_tokens") == CONTEXT_TOKENS:
                    write_state(cfg, phase=phase_of(status), instance_id=inst.get("id"),
                                instance_started_at=inst.get("started_at"))
                    ready = True
                    print(f"ready: pid={child.pid} instance={inst.get('id', '?')[:12]}", flush=True)
                    break
            time.sleep(1.0)

        if not ready:
            if stop_requested:
                if child.poll() is None:
                    child.send_signal(signal.SIGTERM)  # handler may not have seen a live child
                _drain(cfg, child)
                write_state(cfg, phase="stopped")
                return 0
            if child.poll() is None:  # deadline expired
                _drain(cfg, child)
            rc = child.wait()
            write_state(cfg, phase="failed", last_error=f"not ready within deadline (exit {rc})")
            print(f"not ready within deadline, child exit {rc}", file=sys.stderr)
            return 1

        # Monitor the ready child. Unexpected exit => bounded retries.
        # The SIGTERM handler already forwarded one SIGTERM to the child;
        # give it the drain window, then escalate so shutdown always
        # terminates even if the child ignores SIGTERM.
        stop_at: float | None = None
        while True:
            try:
                rc = child.wait(timeout=0.5)
                break
            except subprocess.TimeoutExpired:
                pass
            if stop_requested and stop_at is None:
                stop_at = time.monotonic()
            elif stop_at is not None and time.monotonic() - stop_at > cfg.drain_s:
                child.kill()
                rc = child.wait()
                break
        if stop_requested:
            write_state(cfg, phase="stopped")
            print("stopped by request", flush=True)
            return 0
        now = time.time()
        retries = [t for t in retries if now - t < cfg.retry_window_s] + [now]
        if len(retries) > cfg.max_retries:
            write_state(cfg, phase="failed", last_error=f"child exited rc={rc}; retries exhausted")
            print(f"child exited rc={rc}; retries exhausted", file=sys.stderr)
            return 1
        write_state(cfg, last_error=f"child exited rc={rc}; restarting")
        print(f"child exited rc={rc}; retry {len(retries)}/{cfg.max_retries}", flush=True)
        time.sleep(2.0)  # reap window before the next attempt


def _drain(cfg: Config, child: subprocess.Popen) -> None:
    """SIGTERM was already forwarded by the handler; wait, then escalate."""
    try:
        child.wait(timeout=cfg.drain_s)
    except subprocess.TimeoutExpired:
        child.kill()
        child.wait()


# --- main -----------------------------------------------------------------------

MAX_MEMORY_RE = re.compile(r"^\d+(\.\d+)?G$")   # server accepts "<N>G" budgets (fractions ok)


def main(argv: list[str]) -> int:
    cfg = config_from_env()
    # usage: inkling.py start [--model KEY] [--max-memory NG] | status | stop | supervise
    if len(argv) >= 2 and argv[1] == "start":
        rest = argv[2:]
        i = 0
        while i < len(rest):
            if rest[i] == "--model" and i + 1 < len(rest):
                if rest[i + 1] not in MODELS:
                    print(f"unknown model {rest[i + 1]!r}; known: {', '.join(MODELS)}",
                          file=sys.stderr)
                    return 2
                cfg.model = rest[i + 1]
                cfg.model_explicit = True
                i += 2
            elif rest[i] == "--max-memory" and i + 1 < len(rest):
                if not MAX_MEMORY_RE.match(rest[i + 1]):
                    print(f"invalid --max-memory {rest[i + 1]!r}; expected '<N>G'",
                          file=sys.stderr)
                    return 2
                cfg.max_memory = rest[i + 1]
                cfg.max_memory_explicit = True
                i += 2
            else:
                break
        if i == len(rest):
            return cmd_start(cfg)
    if len(argv) == 2 and argv[1] in ("status", "stop", "supervise"):
        if argv[1] == "status":
            return cmd_status(cfg)
        if argv[1] == "stop":
            return cmd_stop(cfg)
        return supervise(cfg)
    print("usage: inkling.py start [--model apex-pi|ud-pi] [--max-memory NG] "
          "| status | stop   (supervise is internal)", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
