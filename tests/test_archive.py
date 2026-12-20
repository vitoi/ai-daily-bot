"""Tests for dated report archives."""

from datetime import datetime
from zoneinfo import ZoneInfo

from ai_daily_bot.archive import archive_report


def test_archive_report_writes_shanghai_date_file(tmp_path):
    items = [{"title": "Test", "link": "https://example.com", "source": "https://example.com/feed"}]
    path = archive_report(tmp_path, "daily", items, "摘要正文\nhttps://example.com")
    today = datetime.now(ZoneInfo("Asia/Shanghai")).date().isoformat()
    assert path == tmp_path / "archive" / f"{today}-daily.md"
    text = path.read_text(encoding="utf-8")
    assert "https://example.com" in text
    assert "摘要正文" in text
