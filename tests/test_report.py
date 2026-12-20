"""Tests for report pipeline."""

from unittest.mock import patch

from ai_daily_bot.report import main


@patch("ai_daily_bot.report.send_message")
@patch("ai_daily_bot.report.summarize")
@patch("ai_daily_bot.report.collect_with_status")
def test_main_dry_run_skips_telegram(mock_collect, mock_summarize, mock_send):
    mock_collect.return_value = (
        [{"title": "Test", "link": "https://example.com"}],
        [],
    )
    mock_summarize.return_value = "摘要正文"

    with patch("builtins.print") as mock_print:
        main(["--kind", "daily", "--dry-run"])

    mock_send.assert_not_called()
    mock_print.assert_called_with("摘要正文")


@patch("ai_daily_bot.report.summarize")
@patch("ai_daily_bot.report.collect_with_status")
def test_main_exits_when_summarize_fails(mock_collect, mock_summarize):
    mock_collect.return_value = (
        [{"title": "Test", "link": "https://example.com"}],
        [],
    )
    mock_summarize.side_effect = RuntimeError("缺少环境变量 OPENAI_API_KEY")
    try:
        main(["--kind", "daily", "--dry-run"])
    except SystemExit as exc:
        assert exc.code == 1
    else:
        raise AssertionError("expected SystemExit")


@patch("ai_daily_bot.report.collect_with_status")
def test_main_exits_when_collection_empty(mock_collect):
    mock_collect.return_value = ([], [])
    try:
        main(["--kind", "daily", "--dry-run"])
    except SystemExit as exc:
        assert exc.code == 1
    else:
        raise AssertionError("expected SystemExit")
