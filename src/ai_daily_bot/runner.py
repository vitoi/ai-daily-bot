"""命令行入口：从默认配置采集并输出格式化结果。"""

import sys
from pathlib import Path

from ai_daily_bot.collector import collect_with_status
from ai_daily_bot.formatter import format_candidates, format_failures


def main() -> None:
    """从项目 config/sources.yaml 采集并打印格式化后的候选条目。"""
    root = Path(__file__).resolve().parents[2]
    config_path = root / "config" / "sources.yaml"
    items, failures = collect_with_status(str(config_path))
    if failures:
        print("数据源采集失败:", file=sys.stderr)
        print(format_failures(failures), file=sys.stderr)
    if not items:
        print("未采集到任何条目。", file=sys.stderr)
        raise SystemExit(1)
    print(format_candidates(items))


if __name__ == "__main__":
    main()
