"""Tests for config helpers."""

from ai_daily_bot.config import load_dotenv, load_runtime_config, require_env, require_real_config


def test_load_dotenv_sets_missing_keys(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text("OPENAI_API_KEY=from-file\nTELEGRAM_CHAT_ID=123\n", encoding="utf-8")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "already-set")

    load_dotenv(env_file)

    assert require_env("OPENAI_API_KEY") == "from-file"
    assert require_env("TELEGRAM_CHAT_ID") == "already-set"


def test_runtime_config_replaces_placeholder_env(tmp_path, monkeypatch):
    monkeypatch.setattr("ai_daily_bot.config.project_root", lambda: tmp_path)
    (tmp_path / "secrets.local").write_text(
        "TELEGRAM_BOT_TOKEN=123456:real-token\nTELEGRAM_CHAT_ID=987654\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "YOUR_BOT_TOKEN")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "0")

    load_runtime_config()

    assert require_env("TELEGRAM_BOT_TOKEN") == "123456:real-token"
    assert require_env("TELEGRAM_CHAT_ID") == "987654"


def test_runtime_config_keeps_real_env(tmp_path, monkeypatch):
    monkeypatch.setattr("ai_daily_bot.config.project_root", lambda: tmp_path)
    (tmp_path / "secrets.local").write_text(
        "TELEGRAM_BOT_TOKEN=123456:file-token\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "123456:env-token")

    load_runtime_config()

    assert require_env("TELEGRAM_BOT_TOKEN") == "123456:env-token"


def test_require_env_missing(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    try:
        require_env("OPENAI_API_KEY")
    except RuntimeError as exc:
        assert "OPENAI_API_KEY" in str(exc)
    else:
        raise AssertionError("expected RuntimeError")


def test_require_env_rejects_placeholder(monkeypatch):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "YOUR_BOT_TOKEN")
    try:
        require_real_config("TELEGRAM_BOT_TOKEN")
    except RuntimeError as exc:
        assert "TELEGRAM_BOT_TOKEN" in str(exc)
    else:
        raise AssertionError("expected RuntimeError")
