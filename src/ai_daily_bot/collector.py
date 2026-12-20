"""RSS 与配置源加载、条目采集。"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

import feedparser
import yaml


def load_sources(config_path: str) -> dict[str, Any]:
    """从 YAML 文件加载源配置（如 rss、custom_urls）。"""
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def _entry_time(entry: Any) -> datetime | None:
    """读取条目发布时间；没有可用时间时返回空。"""
    parsed = entry.get("published_parsed") or entry.get("updated_parsed")
    if not parsed:
        return None
    try:
        return datetime(*parsed[:6], tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return None


def collect_with_status(
    config_path: str,
    max_age_hours: int | None = None,
) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    """采集 RSS 条目，并返回失败或空结果的数据源。"""
    config = load_sources(config_path)
    results: list[dict[str, str]] = []
    failures: list[dict[str, str]] = []
    seen_links: set[str] = set()
    cutoff = None
    if max_age_hours is not None:
        cutoff = datetime.now(timezone.utc) - timedelta(hours=max_age_hours)
    for url in config.get("rss", []):
        feed = feedparser.parse(url)
        status = getattr(feed, "status", None)
        if not feed.entries:
            failures.append(
                {
                    "url": url,
                    "status": "" if status is None else str(status),
                    "reason": "empty_or_unreachable",
                }
            )
            continue
        kept = 0
        for entry in feed.entries:
            if kept >= 5:
                break
            published = _entry_time(entry)
            if cutoff is not None and published is not None and published < cutoff:
                continue
            link = (entry.get("link") or "").strip()
            if not link or link in seen_links:
                continue
            seen_links.add(link)
            kept += 1
            results.append(
                {
                    "title": entry.get("title", ""),
                    "link": link,
                    "source": url,
                }
            )
    return results, failures


def collect_titles(config_path: str) -> list[dict[str, str]]:
    """从配置中的 RSS 源抓取每条前 5 条条目的标题与链接。"""
    results, _failures = collect_with_status(config_path)
    return results
