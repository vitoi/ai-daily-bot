"""RSS 与配置源加载、条目采集。"""

from __future__ import annotations

from typing import Any

import feedparser
import yaml


def load_sources(config_path: str) -> dict[str, Any]:
    """从 YAML 文件加载源配置（如 rss、custom_urls）。"""
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def collect_with_status(config_path: str) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    """采集 RSS 条目，并返回失败或空结果的数据源。"""
    config = load_sources(config_path)
    results: list[dict[str, str]] = []
    failures: list[dict[str, str]] = []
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
        for entry in feed.entries[:5]:
            results.append(
                {
                    "title": entry.get("title", ""),
                    "link": entry.get("link", ""),
                    "source": url,
                }
            )
    return results, failures


def collect_titles(config_path: str) -> list[dict[str, str]]:
    """从配置中的 RSS 源抓取每条前 5 条条目的标题与链接。"""
    results, _failures = collect_with_status(config_path)
    return results
