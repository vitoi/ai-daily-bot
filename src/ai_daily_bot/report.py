"""日报/周报入口：采集、摘要、核对、存档、发送。"""

from __future__ import annotations

import argparse
import sys
import time

from ai_daily_bot.archive import archive_report
from ai_daily_bot.collector import collect_with_status
from ai_daily_bot.config import load_runtime_config, project_root
from ai_daily_bot.formatter import format_candidates, format_failures
from ai_daily_bot.summarizer import summarize
from ai_daily_bot.telegram import send_message
from ai_daily_bot.verify import verify_summary

PROMPT_FILES = {
    "daily": "prompts/ai_daily_prompt.md",
    "weekly": "prompts/ai_weekly_prompt.md",
}
ITEM_LIMITS = {
    "daily": (3, 5),
    "weekly": (5, 8),
}
MAX_AGE_HOURS = {
    "daily": 24,
    "weekly": 24 * 7,
}
ATTEMPTS = 3


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="采集 AI 新闻，生成摘要并发送到 Telegram")
    parser.add_argument("--kind", choices=sorted(PROMPT_FILES), default="daily")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="只采集并生成摘要，不发送 Telegram",
    )
    return parser


def _limits(kind: str, item_count: int) -> tuple[int, int]:
    minimum, maximum = ITEM_LIMITS[kind]
    return min(minimum, item_count), min(maximum, item_count)


def build_summary(kind: str, prompt: str, collected: str, items: list[dict[str, str]]) -> str:
    """生成摘要并核对链接；失败时重试。"""
    minimum, maximum = _limits(kind, len(items))
    last_error: Exception | None = None
    for attempt in range(1, ATTEMPTS + 1):
        try:
            summary = summarize(prompt, collected)
            verify_summary(summary, items, minimum, maximum)
            return summary
        except Exception as exc:
            last_error = exc
            print(f"摘要第 {attempt} 次未通过: {exc}", file=sys.stderr)
            if attempt < ATTEMPTS:
                time.sleep(1)
    raise RuntimeError(f"摘要连续 {ATTEMPTS} 次未通过: {last_error}")


def send_with_retry(text: str) -> None:
    """发送失败时重试。"""
    last_error: Exception | None = None
    for attempt in range(1, ATTEMPTS + 1):
        try:
            send_message(text)
            return
        except Exception as exc:
            last_error = exc
            print(f"发送第 {attempt} 次失败: {exc}", file=sys.stderr)
            if attempt < ATTEMPTS:
                time.sleep(1)
    raise RuntimeError(f"发送连续 {ATTEMPTS} 次失败: {last_error}")


def alert_failure(message: str) -> None:
    """尽量把失败原因发到同一个 Telegram 会话。"""
    try:
        send_message(f"日报任务失败：{message}")
    except Exception as exc:
        print(f"失败告警未能发出: {exc}", file=sys.stderr)


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    load_runtime_config()
    root = project_root()
    items, failures = collect_with_status(
        str(root / "config" / "sources.yaml"),
        max_age_hours=MAX_AGE_HOURS[args.kind],
    )
    if failures:
        print("数据源采集失败:", file=sys.stderr)
        print(format_failures(failures), file=sys.stderr)
    if not items:
        message = "未采集到任何条目，停止生成。"
        print(message, file=sys.stderr)
        if not args.dry_run:
            alert_failure(message)
        raise SystemExit(1)

    collected = format_candidates(items)
    prompt = (root / PROMPT_FILES[args.kind]).read_text(encoding="utf-8")
    try:
        summary = build_summary(args.kind, prompt, collected, items)
        archive_path = archive_report(root, args.kind, items, summary)
        print(summary)
        print(f"已存档: {archive_path}", file=sys.stderr)
        if args.dry_run:
            return
        send_with_retry(summary)
    except Exception as exc:
        print(f"日报流程失败: {exc}", file=sys.stderr)
        if not args.dry_run:
            alert_failure(str(exc))
        raise SystemExit(1) from exc
    print("已发送到 Telegram。", file=sys.stderr)


if __name__ == "__main__":
    main()
