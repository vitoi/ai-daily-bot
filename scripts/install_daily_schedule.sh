#!/bin/zsh
set -euo pipefail

ROOT_DIR=$(cd "$(dirname "$0")/.." && pwd)
runner="$ROOT_DIR/scripts/run_daily_if_due.sh"
log="$HOME/ai_daily.log"
line="0 * * * * /bin/zsh $runner >> $log 2>&1"

chmod +x "$runner" "$ROOT_DIR/scripts/ai_daily_report.sh"
mkdir -p "$ROOT_DIR/logs"

existing=$(crontab -l 2>/dev/null || true)
filtered=$(printf '%s\n' "$existing" | grep -v 'run_daily_if_due.sh' || true)
{
  printf '%s\n' "$filtered" | sed '/^$/d'
  printf '%s\n' "$line"
} | crontab -

echo "已安装每天上海时间 09:00 的日报任务。"
echo "检查命令每小时运行一次，只有上海时间 9 点才发送。"
crontab -l
