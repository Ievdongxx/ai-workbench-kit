"""Dispatch a read-only code review to a headless Codex run.

Lesson: ``codex exec`` waits on stdin and hangs forever in a non-interactive
dispatch. Spawn it with ``stdin=subprocess.DEVNULL`` so the process cannot
block on input nobody will send.
"""

from __future__ import annotations

import argparse
import shlex
import subprocess
import sys
from pathlib import Path
from typing import TextIO

TIMEOUT_SECONDS = 1800


def build_prompt(repo: str, focus: str) -> str:
    """Return the READ-ONLY review prompt. Codex must not modify any file."""
    focus_text = focus.strip()
    focus_block = (
        f"\nReview focus: {focus_text}\n" if focus_text else "\nReview the whole repository.\n"
    )
    return (
        "Perform a READ-ONLY code review of the repository at "
        f"{repo}. Do not modify any file, and do not write, create, or delete "
        "anything in the tree.\n"
        f"{focus_block}"
        "Look for correctness bugs, error-handling gaps, security issues "
        "(command injection, unsafe paths), and missing tests.\n"
        "Output a Markdown report. Order findings by severity. For each finding "
        "include the file and line and a concrete fix suggestion.\n"
        "If you find nothing, say so explicitly. Do not modify any file."
    )


def build_command(prompt: str, repo: str, codex_bin: str) -> list[str]:
    """Return the argv for a sandboxed, read-only Codex review."""
    return [
        codex_bin,
        "exec",
        "--sandbox",
        "read-only",
        "--cd",
        str(repo),
        prompt,
    ]


def _emit(stream: TextIO, text: str) -> None:
    if not text:
        return
    stream.write(text)
    if not text.endswith("\n"):
        stream.write("\n")


def _combined(stdout: str, stderr: str) -> str:
    parts = [part for part in (stdout, stderr) if part]
    if not parts:
        return ""
    text = parts[0]
    for part in parts[1:]:
        if not text.endswith("\n"):
            text += "\n"
        text += part
    if not text.endswith("\n"):
        text += "\n"
    return text


def _write_out(path: str, stdout: str, stderr: str) -> int | None:
    try:
        Path(path).write_text(_combined(stdout, stderr), encoding="utf-8")
    except OSError as exc:
        print(f"error: cannot write output file {path}: {exc}", file=sys.stderr)
        return 1
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Dispatch a read-only repository review to headless Codex.",
    )
    parser.add_argument("--repo", required=True, help="Directory to review.")
    parser.add_argument(
        "--focus",
        default="",
        help="Optional free-text review focus.",
    )
    parser.add_argument("--codex-bin", default="codex", dest="codex_bin")
    parser.add_argument(
        "--out",
        default=None,
        help="Also save combined stdout and stderr to this file.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print the exact command and exit without running it.",
    )
    args = parser.parse_args(argv)

    prompt = build_prompt(args.repo, args.focus)
    command = build_command(prompt, args.repo, args.codex_bin)
    if args.dry_run:
        print(shlex.join(command))
        return 0

    try:
        # DEVNULL is required: codex exec reads stdin and hangs without it.
        completed = subprocess.run(
            command,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=TIMEOUT_SECONDS,
        )
    except FileNotFoundError:
        print(
            f"error: codex binary not found: {args.codex_bin}",
            file=sys.stderr,
        )
        return 1
    except subprocess.TimeoutExpired as exc:
        stdout = exc.stdout or ""
        stderr = exc.stderr or ""
        if not isinstance(stdout, str):
            stdout = stdout.decode("utf-8", errors="replace")
        if not isinstance(stderr, str):
            stderr = stderr.decode("utf-8", errors="replace")
        _emit(sys.stdout, stdout)
        if args.out is not None:
            write_error = _write_out(args.out, stdout, stderr)
            if write_error is not None:
                return write_error
        print(
            f"error: codex timed out after {TIMEOUT_SECONDS}s",
            file=sys.stderr,
        )
        return 1

    stdout = completed.stdout or ""
    stderr = completed.stderr or ""
    _emit(sys.stdout, stdout)
    if args.out is not None:
        write_error = _write_out(args.out, stdout, stderr)
        if write_error is not None:
            return write_error
    if completed.returncode != 0:
        detail = f": {stderr.strip()}" if stderr.strip() else ""
        print(
            f"error: codex exited with status {completed.returncode}{detail}",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
