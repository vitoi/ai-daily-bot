"""读取项目根目录 .env、secrets.local 与运行所需配置。"""

from __future__ import annotations

import os
from pathlib import Path

PLACEHOLDER_VALUES = {
    "YOUR_BOT_TOKEN",
    "YOUR_CHAT_ID",
    "YOUR_OPENAI_API_KEY",
    "YOUR_GEMINI_API_KEY",
}


def project_root() -> Path:
    """返回仓库根目录。"""
    return Path(__file__).resolve().parents[2]


def is_placeholder(name: str, value: str | None) -> bool:
    """判断配置值是否仍是占位内容。"""
    text = (value or "").strip()
    if not text or text in PLACEHOLDER_VALUES or text.startswith("YOUR_"):
        return True
    if name == "TELEGRAM_CHAT_ID":
        return text == "0" or not text.lstrip("-").isdigit()
    if name == "TELEGRAM_BOT_TOKEN":
        return ":" not in text
    return False


def read_env_file(path: Path) -> dict[str, str]:
    """读取 KEY=VALUE 配置文件。"""
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip("'").strip('"')
        if key:
            values[key] = value
    return values


def load_dotenv(path: Path | None = None) -> None:
    """把 .env 中的键值写入环境变量；已存在的环境变量保持不变。"""
    env_path = path or (project_root() / ".env")
    for key, value in read_env_file(env_path).items():
        os.environ.setdefault(key, value)


def load_runtime_config() -> None:
    """加载运行配置。文件中的真实值可以覆盖环境里的占位值。"""
    root = project_root()
    load_dotenv(root / ".env")
    file_values: dict[str, str] = {}
    file_values.update(read_env_file(root / ".env"))
    file_values.update(read_env_file(root / "secrets.local"))
    for key, value in file_values.items():
        current = os.environ.get(key)
        if is_placeholder(key, current) and not is_placeholder(key, value):
            os.environ[key] = value


def require_env(name: str) -> str:
    """读取必填环境变量，缺失时抛出明确错误。"""
    value = os.environ.get(name, "").strip()
    if not value:
        raise RuntimeError(f"缺少环境变量 {name}")
    return value


def require_real_config(name: str) -> str:
    """读取必填配置，缺失或仍是占位值时抛出明确错误。"""
    value = require_env(name)
    if is_placeholder(name, value):
        raise RuntimeError(f"缺少有效配置 {name}，请写入 secrets.local 或环境变量")
    return value
