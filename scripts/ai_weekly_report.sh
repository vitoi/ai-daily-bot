#!/bin/zsh
set -euo pipefail

ROOT_DIR=$(cd "$(dirname "$0")/.." && pwd)
PROMPT_FILE="$ROOT_DIR/prompts/ai_weekly_prompt.md"
PYTHON_BIN="$ROOT_DIR/.venv/bin/python"

if [[ -f "$ROOT_DIR/.env" ]]; then
  set -a
  source "$ROOT_DIR/.env"
  set +a
fi

if [[ ! -x "$PYTHON_BIN" ]]; then
  echo "未找到虚拟环境：$PYTHON_BIN" >&2
  echo "请先运行 ./install.sh" >&2
  exit 1
fi

if ! command -v openclaw >/dev/null 2>&1; then
  echo "未找到 openclaw，无法生成并发送周报。" >&2
  exit 1
fi

COLLECTED=$(cd "$ROOT_DIR" && PYTHONPATH=src "$PYTHON_BIN" -m ai_daily_bot.runner)
if [[ -z "$COLLECTED" ]]; then
  echo "采集结果为空，停止生成周报。" >&2
  exit 1
fi

PROMPT=$(cat "$PROMPT_FILE")
MESSAGE="${PROMPT}

以下是本次采集到的候选新闻。请只根据这些条目生成周报，不要编造未出现的新闻：
${COLLECTED}"

openclaw agent --agent main --message "$MESSAGE"
