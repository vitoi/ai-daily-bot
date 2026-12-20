"""Tests for config helpers."""

from ai_daily_bot.config import load_dotenv, require_env


def test_load_dotenv_sets_missing_keys(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text("OPENAI_API_KEY=from-file\nTELEGRAM_CHAT_ID=123\n", encoding="utf-8")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "already-set")

    load_dotenv(env_file)

    assert require_env("OPENAI_API_KEY") == "from-file"
    assert require_env("TELEGRAM_CHAT_ID") == "already-set"


def test_require_env_missing(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    try:
        require_env("OPENAI_API_KEY")
    except RuntimeError as exc:
        assert "OPENAI_API_KEY" in str(exc)
    else:
        raise AssertionError("expected RuntimeError")
