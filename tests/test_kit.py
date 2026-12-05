"""Unit tests for the headless dispatch and review wrappers.

These tests import the scripts by path and never invoke the real grok or
codex binaries.
"""

from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


def _load(module_name: str, filename: str):
    path = Path(__file__).resolve().parents[1] / "scripts" / filename
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


dispatch = _load("dispatch", "dispatch.py")
review = _load("review", "review.py")


class DispatchCommandTest(unittest.TestCase):
    def test_build_command_includes_always_approve_spec_and_max_turns(self) -> None:
        spec_text = "Implement the widget according to this spec."
        command = dispatch.build_command(spec_text, 15, "grok")
        self.assertIn("--always-approve", command)
        self.assertIn(spec_text, command)
        self.assertIn("--max-turns", command)
        self.assertEqual(command[command.index("--max-turns") + 1], "15")


class ReviewCommandTest(unittest.TestCase):
    def test_build_command_is_read_only_exec(self) -> None:
        prompt = review.build_prompt("/tmp/repo", "error handling")
        command = review.build_command(prompt, "/tmp/repo", "codex")
        self.assertIn("exec", command)
        self.assertIn("--sandbox", command)
        self.assertIn("read-only", command)
        self.assertTrue(
            "READ-ONLY" in prompt or "Do not modify" in prompt,
            prompt,
        )


class PublicApiTest(unittest.TestCase):
    def test_modules_expose_main_and_build_command(self) -> None:
        for module in (dispatch, review):
            self.assertTrue(callable(module.main))
            self.assertTrue(callable(module.build_command))


if __name__ == "__main__":
    unittest.main()
