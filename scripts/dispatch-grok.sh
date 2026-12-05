#!/usr/bin/env bash
# Dispatch a task prompt to the Grok Build CLI in headless mode: headless mode requires --always-approve — without it the run stalls waiting for approval, or (as recorded once) exits having written nothing.
# 把任务提示词派给 Grok Build CLI 做无头执行。无头模式必须带 --always-approve，否则会卡死等人工批准，或像实录里那样"成功退出"却什么都没写。
set -euo pipefail

if [[ $# -eq 0 ]]; then
  echo "usage: dispatch-grok.sh \"<prompt>\" [workdir]" >&2
  exit 2
fi

if [[ $# -gt 2 ]]; then
  echo "usage: dispatch-grok.sh \"<prompt>\" [workdir]" >&2
  exit 2
fi

PROMPT=$1

if ! command -v grok >/dev/null 2>&1; then
  echo "error: grok CLI not found in PATH" >&2
  exit 127
fi

if [[ $# -eq 2 ]]; then
  cd -- "$2"
fi

grok --always-approve -p "$PROMPT"
