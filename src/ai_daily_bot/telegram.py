"""通过 Telegram Bot API 发送文本。"""

from __future__ import annotations

import requests

from ai_daily_bot.config import require_real_config

TELEGRAM_TEXT_LIMIT = 4096


def send_message(text: str) -> None:
    """把文本发送到 TELEGRAM_CHAT_ID 指定的会话。"""
    token = require_real_config("TELEGRAM_BOT_TOKEN")
    chat_id = require_real_config("TELEGRAM_CHAT_ID")
    body = text.strip()
    if not body:
        raise RuntimeError("发送内容为空")
    if len(body) > TELEGRAM_TEXT_LIMIT:
        raise RuntimeError(f"发送内容超过 Telegram 限制 {TELEGRAM_TEXT_LIMIT} 字")
    response = requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        json={"chat_id": chat_id, "text": body},
        timeout=30,
    )
    response.raise_for_status()
    payload = response.json()
    if not payload.get("ok"):
        raise RuntimeError(f"Telegram 发送失败: {payload}")
