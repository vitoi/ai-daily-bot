#!/bin/zsh
set -euo pipefail

ROOT_DIR=$(cd "$(dirname "$0")/.." && pwd)
hour=$(TZ=Asia/Shanghai date +%H)
today=$(TZ=Asia/Shanghai date +%F)
stamp="$ROOT_DIR/logs/daily-sent-$today"

if [[ "${FORCE_DAILY:-}" != "1" && "$hour" != "09" ]]; then
  if [[ "${DRY_DAILY:-}" == "1" ]]; then
    echo "skip hour=$hour date=$today"
  fi
  exit 0
fi

if [[ -f "$stamp" && "${FORCE_DAILY:-}" != "1" ]]; then
  if [[ "${DRY_DAILY:-}" == "1" ]]; then
    echo "skip already-sent date=$today"
  fi
  exit 0
fi

if [[ "${DRY_DAILY:-}" == "1" ]]; then
  echo "due date=$today"
  exit 0
fi

mkdir -p "$ROOT_DIR/logs"
"$ROOT_DIR/scripts/ai_daily_report.sh"
touch "$stamp"
