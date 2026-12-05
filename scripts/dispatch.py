"""Dispatch a written spec (任务书) to a headless Grok Build run.

Lesson: without approval, a headless ``grok`` run cannot finish its work —
in one recorded run it exited "successfully" having written nothing at all;
in others it stalls waiting for an approval nobody is attached to answer.
Every invocation therefore passes ``--always-approve`` so the run can
finish unattended.
"""

from __future__ import annotations

import argparse
import shlex
import subprocess
import sys
from pathlib import Path
from typing import TextIO

TIMEOUT_SECONDS = 1800


def build_command(spec_text: str, max_turns: int, grok_bin: str) -> list[str]:
    """Return the argv for a headless Grok Build implementation run."""
    return [
        grok_bin,
        "--always-approve",
        "--no-subagents",
        "--max-turns",
        str(max_turns),
        "-p",
        spec_text,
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
        description="Dispatch a Markdown spec to headless Grok Build.",
    )
    parser.add_argument("--spec", required=True, help="Path to a Markdown spec file.")
    parser.add_argument("--cwd", required=True, help="Target working directory.")
    parser.add_argument("--max-turns", type=int, default=15, dest="max_turns")
    parser.add_argument("--grok-bin", default="grok", dest="grok_bin")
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

    spec_path = Path(args.spec)
    try:
        spec_text = spec_path.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"error: cannot read spec {spec_path}: {exc}", file=sys.stderr)
        return 1

    command = build_command(spec_text, args.max_turns, args.grok_bin)
    if args.dry_run:
        print(shlex.join(command))
        return 0

    try:
        completed = subprocess.run(
            command,
            cwd=args.cwd,
            capture_output=True,
            text=True,
            timeout=TIMEOUT_SECONDS,
        )
    except FileNotFoundError:
        print(
            f"error: grok binary not found: {args.grok_bin}",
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
            f"error: grok timed out after {TIMEOUT_SECONDS}s",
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
            f"error: grok exited with status {completed.returncode}{detail}",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
