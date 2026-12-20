"""日报/周报入口：采集、摘要、发送。"""

from __future__ import annotations

import argparse
import sys

from ai_daily_bot.collector import collect_with_status
from ai_daily_bot.config import load_runtime_config, project_root
from ai_daily_bot.formatter import format_candidates, format_failures
from ai_daily_bot.summarizer import summarize
from ai_daily_bot.telegram import send_message

PROMPT_FILES = {
    "daily": "prompts/ai_daily_prompt.md",
    "weekly": "prompts/ai_weekly_prompt.md",
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="采集 AI 新闻，生成摘要并发送到 Telegram")
    parser.add_argument("--kind", choices=sorted(PROMPT_FILES), default="daily")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="只采集并生成摘要，不发送 Telegram",
    )
    return parser


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    load_runtime_config()
    root = project_root()
    items, failures = collect_with_status(str(root / "config" / "sources.yaml"))
    if failures:
        print("数据源采集失败:", file=sys.stderr)
        print(format_failures(failures), file=sys.stderr)
    if not items:
        print("未采集到任何条目，停止生成。", file=sys.stderr)
        raise SystemExit(1)

    collected = format_candidates(items)
    prompt = (root / PROMPT_FILES[args.kind]).read_text(encoding="utf-8")
    try:
        summary = summarize(prompt, collected)
        print(summary)
        if args.dry_run:
            return
        send_message(summary)
    except Exception as exc:
        print(f"日报流程失败: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
    print("已发送到 Telegram。", file=sys.stderr)


if __name__ == "__main__":
    main()
