"""Tests for summary verification."""

from ai_daily_bot.verify import verify_summary

ITEMS = [
    {"title": "One", "link": "https://example.com/one"},
    {"title": "Two", "link": "https://example.com/two"},
    {"title": "Three", "link": "https://example.com/three"},
]


def test_verify_summary_accepts_collected_links():
    summary = (
        "1. https://example.com/one\n2. https://example.com/two\n3. https://example.com/three\n"
    )
    verify_summary(summary, ITEMS, 3, 5)


def test_verify_summary_rejects_unknown_link():
    summary = "1. https://example.com/one\n2. https://evil.example/not-collected\n"
    try:
        verify_summary(summary, ITEMS, 1, 5)
    except RuntimeError as exc:
        assert "之外" in str(exc)
    else:
        raise AssertionError("expected RuntimeError")


def test_extract_links_strips_trailing_punctuation():
    from ai_daily_bot.verify import extract_links

    assert extract_links("见 https://example.com/one。") == ["https://example.com/one"]


def test_verify_summary_rejects_missing_links():
    try:
        verify_summary("只有文字，没有链接", ITEMS, 1, 5)
    except RuntimeError as exc:
        assert "原文链接" in str(exc)
    else:
        raise AssertionError("expected RuntimeError")
