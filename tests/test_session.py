"""Session-control tests for inkling.py.

Runs the real controller and supervisor as subprocesses against stub Splash
children (tests/stub_splash.py) on a scratch port with scratch state
directories, launchd disabled. Covers the acceptance checks from
IMPLEMENTATION_PLAN.md step 4 that do not require the live M5 stack:
concurrent starts, repeated stops, stale state, wrong PID, occupied port,
a busy stop, startup timeout, crash retries and no retry after stop.
"""

import contextlib
import importlib.util
import json
import os
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
INKLING = HERE.parent / "inkling.py"
STUB = HERE / "stub_splash.py"
FIXTURES = HERE / "fixtures"

MODEL_ID = "IsValorum/Inkling-2-Mini-pi-adapted-APEX-I-NanoPlus-V2.1-GGUF"


def load_inkling():
    """Load inkling.py as a module.

    The module must be registered in sys.modules before exec_module: its
    dataclass annotations are strings (`from __future__ import annotations`),
    and dataclasses resolves them via sys.modules[cls.__module__], which fails
    under Python 3.12 otherwise.
    """
    spec = importlib.util.spec_from_file_location("inkling", INKLING)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class SessionTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.port = free_port()
        self.tmp = Path(tempfile.mkdtemp(prefix="inkling-test-"))
        self.app_support = self.tmp / "state"
        self.logs_dir = self.tmp / "logs"
        self.stub_flags: list[str] = []
        self.extra_env: dict[str, str] = {}
        self._tracked_procs: list[subprocess.Popen] = []

    def tearDown(self) -> None:
        self._kill_all()
        subprocess.run(["rm", "-rf", str(self.tmp)], check=False)

    # -- helpers ---------------------------------------------------------------

    def env(self, **extra: str) -> dict[str, str]:
        env = dict(os.environ)
        env.update(
            INKLING_PORT=str(self.port),
            INKLING_APP_SUPPORT=str(self.app_support),
            INKLING_LOGS_DIR=str(self.logs_dir),
            INKLING_USE_LAUNCHD="0",
            INKLING_READY_DEADLINE_S=extra.pop("ready_deadline", "20"),
            INKLING_STOP_DEADLINE_S=extra.pop("stop_deadline", "20"),
            INKLING_DRAIN_S=extra.pop("drain", "3"),
        )
        env.update({k: str(v) for k, v in extra.items()})
        if "stub" not in extra:
            env["INKLING_STUB_COMMAND"] = json.dumps(
                [sys.executable, str(STUB), "--port", str(self.port), *self.stub_flags])
        else:
            env.pop("INKLING_STUB_COMMAND", None)
        return env

    def run_inkling(self, command: str, *flags: str,
                    timeout: float = 90) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(INKLING), command, *flags],
            capture_output=True, text=True, timeout=timeout, env=self.env())

    def start_stub(self, *flags: str) -> subprocess.Popen:
        """A bare listener with no managed session behind it."""
        proc = subprocess.Popen(
            [sys.executable, str(STUB), "--port", str(self.port), *flags],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            stdin=subprocess.DEVNULL, start_new_session=True)
        self._tracked_procs.append(proc)
        self._wait_port_open()
        return proc

    def _wait_port_open(self, timeout: float = 10) -> None:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            with socket.socket() as s:
                s.settimeout(0.5)
                if s.connect_ex(("127.0.0.1", self.port)) == 0:
                    return
            time.sleep(0.2)
        self.fail(f"port {self.port} never opened")

    def _wait_port_closed(self, timeout: float = 20) -> None:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            with socket.socket() as s:
                s.settimeout(0.5)
                if s.connect_ex(("127.0.0.1", self.port)) != 0:
                    return
            time.sleep(0.3)
        self.fail(f"port {self.port} still open")

    def read_state(self) -> dict | None:
        try:
            return json.loads((self.app_support / "session.json").read_text())
        except FileNotFoundError:
            return None

    def write_state(self, state: dict) -> None:
        self.app_support.mkdir(parents=True, exist_ok=True)
        (self.app_support / "session.json").write_text(json.dumps(state))

    def wait_state_phase(self, phase: str, timeout: float = 60) -> dict:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            state = self.read_state()
            if state and state.get("phase") == phase:
                return state
            time.sleep(0.5)
        self.fail(f"state never reached phase {phase!r}; last={self.read_state()}")

    def _kill_all(self) -> None:
        state = self.read_state() or {}
        for key in ("supervisor_pid", "splash_pid"):
            pid = state.get(key)
            if isinstance(pid, int):
                self._sig(pid, signal.SIGTERM)
        tracked_pids = [p.pid for p in self._tracked_procs]
        for pid in tracked_pids:
            self._sig(pid, signal.SIGTERM)
        for proc in self._tracked_procs:
            with contextlib.suppress(Exception):
                proc.wait(timeout=10)
        try:
            out = subprocess.run(["/usr/sbin/lsof", "-ti", f"tcp:{self.port}",
                                  "-sTCP:LISTEN"], capture_output=True, text=True).stdout
            for pid in out.split():
                self._sig(int(pid), signal.SIGTERM)
        except Exception:
            pass
        deadline = time.monotonic() + 8
        while time.monotonic() < deadline:
            alive = [p for p in tracked_pids if self._alive(p)]
            if not alive and not self._port_listening():
                break
            time.sleep(0.3)
        for pid in (*tracked_pids,
                    *[state.get(k) for k in ("supervisor_pid", "splash_pid")
                      if isinstance(state.get(k), int)]):
            self._sig(pid, signal.SIGKILL)

    @staticmethod
    def _alive(pid: int) -> bool:
        try:
            os.kill(pid, 0)
            return True
        except ProcessLookupError:
            return False

    @classmethod
    def _sig(cls, pid, sig) -> None:
        if not isinstance(pid, int):
            return
        try:
            os.kill(pid, sig)
        except (ProcessLookupError, PermissionError):
            pass

    def _port_listening(self) -> bool:
        with socket.socket() as s:
            s.settimeout(0.5)
            return s.connect_ex(("127.0.0.1", self.port)) == 0

    def assertStarted(self, result: subprocess.CompletedProcess) -> dict:
        self.assertEqual(result.returncode, 0, f"start failed: {result.stderr}")
        state = self.read_state()
        self.assertIsNotNone(state)
        self.assertIn(state["phase"], ("ready", "idle-released", "recovering"),
                      f"unexpected phase {state['phase']!r}")
        self.assertTrue(state.get("splash_pid"))
        return state

    def assertGone(self) -> None:
        self._wait_port_closed()
        self.assertIsNone(self.read_state(), "state file survived stop")


# -- lifecycle ------------------------------------------------------------------

class TestLifecycle(SessionTestCase):
    def test_start_status_stop_cycle(self):
        self.assertStarted(self.run_inkling("start"))
        status = self.run_inkling("status")
        self.assertIn('"ready"', status.stdout)
        self.assertIn(MODEL_ID, status.stdout)
        self.run_inkling("stop")
        self.assertGone()

    def test_stop_when_absent_succeeds(self):
        result = self.run_inkling("stop")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("already absent", result.stdout)

    def test_stop_removes_stale_state_without_listener(self):
        self.write_state({"phase": "ready", "splash_pid": 999_999_999,
                          "recipe_hash": "x"})
        result = self.run_inkling("stop")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIsNone(self.read_state())

    def test_repeated_stop_is_idempotent(self):
        self.assertStarted(self.run_inkling("start"))
        self.assertEqual(self.run_inkling("stop").returncode, 0)
        self.assertEqual(self.run_inkling("stop").returncode, 0)

    def test_start_reuses_healthy_session(self):
        first = self.assertStarted(self.run_inkling("start"))
        second = self.run_inkling("start")
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertIn("REUSED", second.stdout)
        self.assertEqual(self.read_state()["splash_pid"], first["splash_pid"],
                         "reuse spawned a second child")


# -- rejection paths --------------------------------------------------------------

class TestRejections(SessionTestCase):
    def test_start_rejects_foreign_listener(self):
        foreign = self.start_stub()
        result = self.run_inkling("start")
        self.assertEqual(result.returncode, 2)
        self.assertIn("REJECT", result.stderr)
        self.assertTrue(self._alive(foreign.pid), "foreign listener was signalled")

    def test_status_reports_foreign_listener(self):
        self.start_stub()
        status = self.run_inkling("status")
        self.assertIn("foreign-listener", status.stdout)

    def test_stop_refuses_foreign_listener(self):
        foreign = self.start_stub()
        result = self.run_inkling("stop")
        self.assertEqual(result.returncode, 2)
        self.assertIn("REFUSED", result.stderr)
        self.assertTrue(self._alive(foreign.pid), "foreign listener was signalled")

    def test_start_rejects_recipe_change(self):
        self.assertStarted(self.run_inkling("start"))
        state = self.read_state()
        state["recipe_hash"] = "deadbeef"
        self.write_state(state)
        result = self.run_inkling("start")
        self.assertEqual(result.returncode, 2)
        self.assertIn("recipe changed", result.stderr)

    def test_start_rejects_mismatched_pid(self):
        self.assertStarted(self.run_inkling("start"))
        state = self.read_state()
        # a live pid that is not the child: a detached sleeper
        sleeper = subprocess.Popen(["/bin/sleep", "30"], start_new_session=True)
        self.addCleanup(self._sig, sleeper.pid, signal.SIGKILL)
        state["splash_pid"] = sleeper.pid
        self.write_state(state)
        result = self.run_inkling("start")
        self.assertEqual(result.returncode, 2)
        self.assertIn("instance.pid", result.stderr)

    def test_stop_refuses_busy_session(self):
        self.stub_flags = ["--busy"]
        self.assertStarted(self.run_inkling("start"))
        result = self.run_inkling("stop")
        self.assertEqual(result.returncode, 2)
        self.assertIn("BUSY", result.stderr)
        self.assertTrue(self._port_listening(), "busy session was stopped anyway")


# -- failure and recovery -----------------------------------------------------------

class TestFailureRecovery(SessionTestCase):
    def test_startup_timeout_fails_and_cleans_up(self):
        self.stub_flags = ["--ready-after", "9999"]
        env_ready_deadline = "6"
        result = subprocess.run(
            [sys.executable, str(INKLING), "start"],
            capture_output=True, text=True, timeout=60,
            env=self.env(ready_deadline=env_ready_deadline))
        self.assertEqual(result.returncode, 1)
        self.assertIn("START FAILED", result.stderr)
        self._wait_port_closed()
        self.assertIsNone(self.read_state(), "failed session left state behind")

    def test_unexpected_exit_retries_at_most_twice(self):
        self.stub_flags = ["--crash-after", "2"]
        self.assertStarted(self.run_inkling("start"))
        state = self.wait_state_phase("failed", timeout=90)
        self.assertIn("retries exhausted", state["last_error"])
        self._wait_port_closed()
        # initial attempt + exactly two retries: three per-launch logs
        logs = list(self.logs_dir.glob("splash-*.log"))
        self.assertEqual(len(logs), 3, f"expected 3 attempts, logs: {logs}")

    def test_stop_after_crash_prevents_further_retries(self):
        self.stub_flags = ["--crash-after", "2"]
        self.assertStarted(self.run_inkling("start"))
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            state = self.read_state() or {}
            if "restarting" in (state.get("last_error") or ""):
                break
            time.sleep(0.3)
        else:
            self.fail("supervisor never recorded the first crash")
        logs_before = len(list(self.logs_dir.glob("splash-*.log")))
        supervisor_pid = state["supervisor_pid"]
        result = self.run_inkling("stop")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertGone()
        self.assertFalse(self._alive(supervisor_pid), "supervisor survived stop")
        time.sleep(6)  # longer than the pre-retry reap window
        self.assertFalse(self._port_listening(), "a retry appeared after stop")
        logs_after = len(list(self.logs_dir.glob("splash-*.log")))
        self.assertEqual(logs_before, logs_after, "supervisor spawned after stop")

    def test_stop_while_child_down_signals_pending_supervisor(self):
        # Hit the recovery window directly: child crashed, supervisor alive
        # and about to retry, no listener on the port. Stop must go through
        # the supervisor instead of treating the state as stale.
        self.stub_flags = ["--crash-after", "2"]
        self.assertStarted(self.run_inkling("start"))
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            state = self.read_state() or {}
            if "restarting" in (state.get("last_error") or ""):
                break
            time.sleep(0.2)
        else:
            self.fail("supervisor never recorded the first crash")
        supervisor_pid = state["supervisor_pid"]
        self.assertTrue(self._alive(supervisor_pid))
        result = self.run_inkling("stop")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertGone()
        self.assertFalse(self._alive(supervisor_pid), "supervisor survived stop")
        time.sleep(6)
        self.assertFalse(self._port_listening(), "a retry appeared after stop")

    def test_supervisor_passes_watchdog_pid_to_child(self):
        self.assertStarted(self.run_inkling("start"))
        state = self.read_state()
        with urllib.request.urlopen(
                f"http://127.0.0.1:{self.port}/status", timeout=5) as resp:
            status = json.loads(resp.read())
        self.assertEqual(status["app_pid"], state["supervisor_pid"],
                         "SPLASH_APP_PID was not passed to the child")


# -- status phases --------------------------------------------------------------------

class TestStatusPhases(SessionTestCase):
    def test_status_stopped(self):
        status = self.run_inkling("status")
        self.assertEqual(status.returncode, 0)
        self.assertIn('"stopped"', status.stdout)

    def test_status_recovering(self):
        # Permanent recovery is not "ready": start must wait it out and time
        # out cleanly, and the phase mapping must still label it recovering.
        self.stub_flags = ["--recovering"]
        result = self.run_inkling("start")
        self.assertEqual(result.returncode, 1)
        self.assertIn("not ready", result.stderr)
        self._wait_port_closed()

    def test_status_idle_released(self):
        self.stub_flags = ["--released"]
        self.assertStarted(self.run_inkling("start"))
        status = self.run_inkling("status")
        self.assertIn("idle-released", status.stdout)
        self.assertIn('"weights_released": true', status.stdout)

    def test_start_waits_out_transient_recovery(self):
        self.stub_flags = ["--recovering-for", "3"]
        self.assertStarted(self.run_inkling("start"))
        status = self.run_inkling("status")
        self.assertIn('"ready"', status.stdout)


# -- concurrency ------------------------------------------------------------------------

class TestConcurrency(SessionTestCase):
    def test_concurrent_starts_share_one_session(self):
        results: list[subprocess.CompletedProcess] = []

        def run():
            results.append(self.run_inkling("start", timeout=120))

        threads = [threading.Thread(target=run) for _ in range(2)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=120)
        self.assertEqual(len(results), 2)
        for r in results:
            self.assertEqual(r.returncode, 0, r.stderr)
        state = self.read_state()
        children = [r.stdout for r in results if "REUSED" not in r.stdout]
        self.assertEqual(len(children), 1, "two children were launched")
        self.assertTrue(self._alive(state["splash_pid"]))


class TestModelSelection(SessionTestCase):
    """--model profile selection: state recording and cross-model rejection."""

    def test_start_records_model_profile_in_state(self):
        self.assertStarted(self.run_inkling("start"))
        self.assertEqual(self.read_state().get("model"), "apex-pi")

    def test_start_rejects_explicit_model_mismatch(self):
        self.assertStarted(self.run_inkling("start"))
        result = subprocess.run(
            [sys.executable, str(INKLING), "start", "--model", "ud-pi"],
            capture_output=True, text=True, timeout=90, env=self.env())
        self.assertEqual(result.returncode, 2)
        self.assertIn("--model ud-pi", result.stderr)
        self.assertIn("inkling stop", result.stderr)

    def test_start_rejects_unknown_model(self):
        result = subprocess.run(
            [sys.executable, str(INKLING), "start", "--model", "nope"],
            capture_output=True, text=True, timeout=90, env=self.env())
        self.assertEqual(result.returncode, 2)
        self.assertIn("unknown model", result.stderr)

    def test_max_memory_override_reuse_and_mismatch(self):
        self.assertStarted(self.run_inkling("start", "--max-memory", "13G"))
        self.assertEqual(self.read_state().get("max_memory"), "13G")
        # same override: recognized as the same recipe (regression: the
        # readiness check used to hash without the override and time out)
        again = self.run_inkling("start", "--max-memory", "13G")
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertIn("REUSED", again.stdout)
        # different override: rejected
        diff = self.run_inkling("start", "--max-memory", "15G")
        self.assertEqual(diff.returncode, 2)
        self.assertIn("--max-memory 15G", diff.stderr)

    def test_model_selection_survives_stub_mode(self):
        """Stub children announce the apex id; state model must still be set."""
        state = self.assertStarted(self.run_inkling("start"))
        self.assertEqual(state.get("model"), "apex-pi")
        # ownership must accept the recorded profile
        result = self.run_inkling("start")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("REUSED", result.stdout)


# -- busy-check against the real Splash schema --------------------------------------------

class TestBusyLogic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.real_status = json.loads((FIXTURES / "status_ready.json").read_text())
        cls.mod = load_inkling()

    def test_real_idle_status_is_not_busy(self):
        self.assertIsNone(self.mod.busy_reason(self.real_status))
        self.assertEqual(self.mod.phase_of(self.real_status), "ready")

    def test_phase_mapping(self):
        mutations = {
            "recovering": {"transport": {"recovering": True}},
            "restoring": {"weights": {"restoring": True}},
            "idle-released": {"weights": {"released": True}},
            "starting": {"ready": False},
        }
        for expected, patch in mutations.items():
            status = json.loads(json.dumps(self.real_status))
            for key, values in patch.items():
                if isinstance(values, dict):
                    status[key].update(values)
                else:
                    status[key] = values
            self.assertEqual(self.mod.phase_of(status), expected, f"phase for {patch}")

    def test_active_markers_are_busy(self):
        for mutation in (
            {"scheduler": {"decoding": 1}},
            {"scheduler": {"queued": 2}},
            {"frontend": {"active": 1}},
            {"http": {"requests": {"active": 1}}},
            {"admission": {"waiting": 1}},
            {"admission": {"draining": True}},
            {"weights": {"restoring": True}},
            {"transport": {"recovering": True}},
        ):
            status = json.loads(json.dumps(self.real_status))
            for key, patch in mutation.items():
                status[key].update(patch)
            self.assertIsNotNone(self.mod.busy_reason(status), f"missed {mutation}")

    def test_stale_status_cannot_establish_activity(self):
        status = json.loads(json.dumps(self.real_status))
        status["transport"]["status_stale"] = True
        self.assertIn("stale", self.mod.busy_reason(status))

    def test_missing_activity_sections_are_not_idle(self):
        for key in ("transport", "weights", "admission", "scheduler", "frontend", "http"):
            status = json.loads(json.dumps(self.real_status))
            del status[key]
            reason = self.mod.busy_reason(status)
            self.assertIsNotNone(reason, f"missing {key} read as idle")
            self.assertIn(key, reason)

    def test_missing_nested_http_requests_is_not_idle(self):
        status = json.loads(json.dumps(self.real_status))
        del status["http"]["requests"]
        reason = self.mod.busy_reason(status)
        self.assertIsNotNone(reason)
        self.assertIn("http", reason)


if __name__ == "__main__":
    unittest.main()
