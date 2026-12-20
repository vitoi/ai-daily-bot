"""调用 OpenAI 兼容接口生成日报或周报摘要。"""

from __future__ import annotations

import os

import requests

from ai_daily_bot.config import require_env


def summarize(prompt: str, collected: str) -> str:
    """根据提示词和采集结果生成中文摘要。"""
    api_key = require_env("OPENAI_API_KEY")
    base_url = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini").strip() or "gpt-4o-mini"
    message = (
        f"{prompt.strip()}\n\n"
        "以下是本次采集到的候选新闻。请只根据这些条目生成内容，不要编造未出现的新闻：\n"
        f"{collected.strip()}"
    )
    response = requests.post(
        f"{base_url}/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": model,
            "messages": [
                {"role": "system", "content": "你是严谨的中文科技编辑，只根据给定材料写作。"},
                {"role": "user", "content": message},
            ],
            "temperature": 0.2,
        },
        timeout=180,
    )
    response.raise_for_status()
    payload = response.json()
    try:
        content = payload["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise RuntimeError("模型返回结果缺少摘要正文") from exc
    text = (content or "").strip()
    if not text:
        raise RuntimeError("模型返回了空摘要")
    return text
