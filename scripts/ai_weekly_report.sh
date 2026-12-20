#!/bin/zsh
set -euo pipefail

ROOT_DIR=$(cd "$(dirname "$0")/.." && pwd)
PYTHON_BIN="$ROOT_DIR/.venv/bin/python"

if [[ ! -x "$PYTHON_BIN" ]]; then
  echo "未找到虚拟环境：$PYTHON_BIN" >&2
  echo "请先运行 ./install.sh" >&2
  exit 1
fi

cd "$ROOT_DIR"
PYTHONPATH=src "$PYTHON_BIN" -m ai_daily_bot.report --kind weekly
