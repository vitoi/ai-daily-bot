"""读取项目根目录 .env 与运行所需配置。"""

from __future__ import annotations

import os
from pathlib import Path


def project_root() -> Path:
    """返回仓库根目录。"""
    return Path(__file__).resolve().parents[2]


def load_dotenv(path: Path | None = None) -> None:
    """把 .env 中的键值写入环境变量；已存在的环境变量保持不变。"""
    env_path = path or (project_root() / ".env")
    if not env_path.is_file():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip("'").strip('"')
        if key:
            os.environ.setdefault(key, value)


def require_env(name: str) -> str:
    """读取必填环境变量，缺失时抛出明确错误。"""
    value = os.environ.get(name, "").strip()
    if not value:
        raise RuntimeError(f"缺少环境变量 {name}")
    return value
