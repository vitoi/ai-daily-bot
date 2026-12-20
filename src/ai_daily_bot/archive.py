"""按日期保存当天采集结果和最终摘要。"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from ai_daily_bot.formatter import format_candidates


def archive_report(root: Path, kind: str, items: list[dict[str, str]], summary: str) -> Path:
    """把当天日报或周报写入 archive 目录，并返回文件路径。"""
    today = datetime.now(ZoneInfo("Asia/Shanghai")).date().isoformat()
    directory = root / "archive"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{today}-{kind}.md"
    body = (
        f"# {today} {kind}\n\n"
        "## 采集结果\n\n"
        f"{format_candidates(items)}\n\n"
        "## 摘要\n\n"
        f"{summary.strip()}\n"
    )
    path.write_text(body, encoding="utf-8")
    return path
