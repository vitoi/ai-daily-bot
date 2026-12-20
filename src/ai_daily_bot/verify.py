"""核对摘要是否只引用本次采集到的原文链接。"""

from __future__ import annotations

import re

URL_PATTERN = re.compile(r"https?://[^\s)）\]]+")


def extract_links(text: str) -> list[str]:
    """按出现顺序提取摘要中的链接，并去掉末尾标点。"""
    links: list[str] = []
    for raw in URL_PATTERN.findall(text):
        link = raw.rstrip(".,;，。；>」』\"'")
        if link not in links:
            links.append(link)
    return links


def verify_summary(
    summary: str,
    items: list[dict[str, str]],
    minimum: int,
    maximum: int,
) -> None:
    """摘要必须引用本次采集链接，且条数落在允许范围内。"""
    allowed = {item["link"] for item in items if item.get("link")}
    links = extract_links(summary)
    if not links:
        raise RuntimeError("摘要没有引用本次采集到的原文链接")
    unknown = [link for link in links if link not in allowed]
    if unknown:
        raise RuntimeError("摘要引用了本次采集结果之外的链接")
    if len(links) < minimum or len(links) > maximum:
        raise RuntimeError(f"摘要引用链接数为 {len(links)}，要求 {minimum}-{maximum} 条")
