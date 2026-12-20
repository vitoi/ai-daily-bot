"""Tests for summarizer module."""

from unittest.mock import Mock, patch

from ai_daily_bot.summarizer import summarize


@patch("ai_daily_bot.summarizer.requests.post")
def test_summarize_returns_model_text(mock_post, monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("OPENAI_MODEL", "gpt-4o-mini")
    response = Mock()
    response.json.return_value = {"choices": [{"message": {"content": "  日报正文  "}}]}
    mock_post.return_value = response

    text = summarize("写日报", "1. News\n   https://example.com")

    assert text == "日报正文"
    mock_post.assert_called_once()
    assert mock_post.call_args.kwargs["json"]["model"] == "gpt-4o-mini"
    assert mock_post.call_args.kwargs["timeout"] == 180
