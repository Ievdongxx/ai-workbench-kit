#!/usr/bin/env bash
# Dispatch a drafting or translation prompt to the gemini-api CLI. Thinking models time out at roughly 120 seconds, so a prompt longer than 6000 characters is rejected and long tasks must be split into smaller chunks; the call is wrapped with timeout 150 when that command is available.
# 把起草或翻译提示词派给 gemini-api CLI。思考型模型大约 120 秒会超时，超过 6000 字符的提示词会被拒绝，长任务必须拆成更小的块；系统有 timeout 命令时用 timeout 150 包住调用。
set -euo pipefail

if [[ $# -eq 0 ]]; then
  echo "usage: dispatch-gemini.sh \"<prompt>\"" >&2
  exit 2
fi

if [[ $# -gt 1 ]]; then
  echo "usage: dispatch-gemini.sh \"<prompt>\"" >&2
  exit 2
fi

PROMPT=$1

# Count characters (not bytes) locale-independently via python3 when available.
if command -v python3 >/dev/null 2>&1; then
  PROMPT_LEN=$(python3 -c 'import sys; print(len(sys.argv[1]))' "$PROMPT")
else
  PROMPT_LEN=${#PROMPT}
fi

if ((PROMPT_LEN > 6000)); then
  echo "error: prompt is ${PROMPT_LEN} characters (limit 6000). Thinking models time out at roughly 120 seconds; long tasks must be split. Split the task into smaller chunks." >&2
  exit 3
fi

if ! command -v gemini-api >/dev/null 2>&1; then
  echo "error: gemini-api CLI not found in PATH" >&2
  exit 127
fi

if command -v timeout >/dev/null 2>&1; then
  timeout 150 gemini-api generate "$PROMPT"
else
  gemini-api generate "$PROMPT"
fi
