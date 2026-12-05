#!/usr/bin/env bash
# Dispatch a task prompt or a code review to the Codex CLI non-interactively. stdin MUST be closed with < /dev/null, otherwise codex exec waits on stdin forever and hangs.
# 把任务提示词或代码审查派给 Codex CLI 做非交互执行。必须用 < /dev/null 关闭 stdin，否则 Codex 会傻等输入挂死。
set -euo pipefail

if [[ $# -eq 0 ]]; then
  echo "usage: dispatch-codex.sh \"<prompt>\" | dispatch-codex.sh review" >&2
  exit 2
fi

if [[ $# -gt 1 ]]; then
  echo "usage: dispatch-codex.sh \"<prompt>\" | dispatch-codex.sh review" >&2
  exit 2
fi

if ! command -v codex >/dev/null 2>&1; then
  echo "error: codex CLI not found in PATH" >&2
  exit 127
fi

if [[ $1 == review ]]; then
  codex exec --sandbox read-only review < /dev/null
else
  PROMPT=$1
  codex exec "$PROMPT" < /dev/null
fi
