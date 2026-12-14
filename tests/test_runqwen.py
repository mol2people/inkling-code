"""Offline checks for the Qwen screen. Never start Splash or run a question."""

import shlex
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import runqwen

ROOT = Path(__file__).resolve().parents[1]


def preview(*args):
    output = subprocess.check_output(
        [sys.executable, str(ROOT / "runqwen.py"), "--dry-run", *args], text=True
    )
    return [shlex.split(line) for line in output.splitlines()
            if " serve " in line or "bench.py " in line]


def option(cmd, flag):
    return cmd[cmd.index(flag) + 1]


class QwenScreen(unittest.TestCase):
    def test_running_inkling_screen_blocks_startup(self):
        with patch.object(subprocess, "run") as process_check, patch.object(subprocess, "Popen") as start:
            process_check.return_value.returncode = 0
            with self.assertRaisesRegex(RuntimeError, "runboth"):
                runqwen.run(*runqwen.commands("qwen4"))
            start.assert_not_called()

    def test_startup_failure_cleans_up_own_server(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.object(runqwen, "ROOT", Path(tmp)),
            patch.object(runqwen, "require_idle"),
            patch.object(runqwen, "wait_ready", side_effect=RuntimeError("timeout")),
            patch.object(subprocess, "Popen") as start,
            patch.object(subprocess, "run") as bench,
        ):
            server = start.return_value
            server.poll.return_value = None
            with self.assertRaisesRegex(RuntimeError, "timeout"):
                runqwen.run(*runqwen.commands("qwen4"))
            bench.assert_not_called()
            server.terminate.assert_called_once()
            server.wait.assert_called_once()

    def test_matched_tool_runs(self):
        commands = preview()
        self.assertEqual(len(commands), 12)
        profiles = set()
        aliases = set()
        for i in range(0, 12, 3):
            server, coding, python = commands[i:i + 3]
            self.assertIn("--offline", server)
            self.assertNotIn("--draft-model", server)
            alias = option(server, "--served-model-name")
            aliases.add(alias)
            port = option(server, "--port")
            self.assertNotEqual(port, "8090")
            self.assertEqual(option(coding, "--suite"), "coding-20")
            self.assertEqual(option(coding, "--ids"), "1,5,9,12,15,19")
            self.assertEqual(option(python, "--suite"), "testset2/python")
            self.assertNotIn("--ids", python)
            for cmd in (coding, python):
                self.assertEqual(option(cmd, "--model"), alias)
                self.assertEqual(option(cmd, "--base-url"), f"http://127.0.0.1:{port}/v1")
                self.assertEqual(option(cmd, "--agentic"), "10")
                self.assertEqual(option(cmd, "--question-budget"), "900")
                self.assertIn("--repl", cmd)
                self.assertIn("--check-tool", cmd)
                self.assertNotIn("--force", cmd)
                profiles.add(option(cmd, "--profile"))
            self.assertEqual(option(coding, "--profile"), option(python, "--profile"))
        self.assertEqual(len(profiles), 4)
        self.assertEqual(len(aliases), 4)

    def test_individual_recipes(self):
        for name, publisher in (("qwen4", "ISTA-DASLab/"), ("swift-qwen4", "ukisai/")):
            server, _, _ = preview("--model", name)
            self.assertTrue(option(server, "--model").startswith(publisher))
            self.assertEqual(option(server, "--max-memory"), "12G")
            self.assertEqual(option(server, "--max-context"), "65536")
            self.assertEqual(option(server, "--kv-format"), "nvfp4")
            self.assertEqual(option(server, "--ple-memory"), "256M")
        server, _, _ = preview("--model", "swift-qwen38")
        self.assertTrue(option(server, "--model-dir").endswith("NanoPlus-V3.gguf"))
        self.assertEqual(option(server, "--max-memory"), "17G")
        self.assertEqual(option(server, "--max-context"), "65521")
        self.assertNotIn("--ple-memory", server)
        server, _, _ = preview("--model", "qwen38")
        self.assertTrue(option(server, "--model-dir").endswith("UD-IQ3_XXS.gguf"))
        self.assertEqual(option(server, "--max-memory"), "15G")
        self.assertEqual(option(server, "--max-context"), "57329")
        self.assertNotIn("--ple-memory", server)
