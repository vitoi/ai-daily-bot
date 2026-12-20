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
    mock_summarize.return_value = "摘要正文\nhttps://example.com"

    with patch("ai_daily_bot.report.archive_report") as mock_archive:
        mock_archive.return_value = "archive/test.md"
        main(["--kind", "daily", "--dry-run"])

    mock_send.assert_not_called()
    mock_archive.assert_called_once()


@patch("ai_daily_bot.report.summarize")
@patch("ai_daily_bot.report.collect_with_status")
def test_main_exits_when_summarize_fails(mock_collect, mock_summarize):
    mock_collect.return_value = (
        [{"title": "Test", "link": "https://example.com"}],
        [],
    )
    mock_summarize.side_effect = RuntimeError("缺少环境变量 OPENAI_API_KEY")
    try:
        with patch("ai_daily_bot.report.time.sleep"):
            main(["--kind", "daily", "--dry-run"])
    except SystemExit as exc:
        assert exc.code == 1
    else:
        raise AssertionError("expected SystemExit")


@patch("ai_daily_bot.report.send_message")
@patch("ai_daily_bot.report.archive_report")
@patch("ai_daily_bot.report.summarize")
@patch("ai_daily_bot.report.collect_with_status")
def test_main_retries_send_and_alerts_on_failure(
    mock_collect, mock_summarize, mock_archive, mock_send
):
    mock_collect.return_value = (
        [{"title": "Test", "link": "https://example.com"}],
        [],
    )
    mock_summarize.return_value = "摘要正文\nhttps://example.com"
    mock_archive.return_value = "archive/test.md"
    mock_send.side_effect = [
        RuntimeError("telegram down"),
        RuntimeError("telegram down"),
        RuntimeError("telegram down"),
        None,
    ]

    try:
        with patch("ai_daily_bot.report.time.sleep"):
            main(["--kind", "daily"])
    except SystemExit as exc:
        assert exc.code == 1
    else:
        raise AssertionError("expected SystemExit")

    assert mock_send.call_count == 4
    assert mock_send.call_args_list[-1].args[0].startswith("日报任务失败：")


@patch("ai_daily_bot.report.collect_with_status")
def test_main_exits_when_collection_empty(mock_collect):
    mock_collect.return_value = ([], [])
    try:
        main(["--kind", "daily", "--dry-run"])
    except SystemExit as exc:
        assert exc.code == 1
    else:
        raise AssertionError("expected SystemExit")
