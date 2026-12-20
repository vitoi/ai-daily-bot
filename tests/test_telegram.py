"""Tests for telegram module."""

from unittest.mock import Mock, patch

from ai_daily_bot.telegram import send_message


@patch("ai_daily_bot.telegram.requests.post")
def test_send_message_posts_to_telegram(mock_post, monkeypatch):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "123456:token")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "42")
    response = Mock()
    response.json.return_value = {"ok": True}
    mock_post.return_value = response

    send_message("hello")

    mock_post.assert_called_once()
    assert mock_post.call_args.kwargs["json"] == {"chat_id": "42", "text": "hello"}
