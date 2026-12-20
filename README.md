# AI Daily Bot

[![CI](https://github.com/YOUR_USERNAME/ai-daily-bot/actions/workflows/ci.yml/badge.svg)](https://github.com/YOUR_USERNAME/ai-daily-bot/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)

AI 日报机器人：从多源抓取 AI 资讯 → 调用模型生成摘要 → Telegram 推送。支持 YAML 配置数据源，无需改代码即可扩展。

---

## 目录

- [功能](#功能)
- [前置要求](#前置要求)
- [快速开始](#快速开始)
- [配置说明](#配置说明)
- [如何获取配置项](#如何获取配置项)
- [运行方式](#运行方式)
- [定时推送](#定时推送)
- [生产部署注意事项](#生产部署注意事项)
- [工作原理](#工作原理)
- [项目结构](#项目结构)
- [常见问题](#常见问题)
- [参与开发](#参与开发)
- [文档与许可](#文档与许可)

---

## 功能

| 功能 | 说明 |
|------|------|
| 每日 AI 摘要 | 多源 RSS + 链接聚合，由 LLM 生成摘要 |
| Telegram 推送 | 摘要发送到指定会话（群组/私聊） |
| 定时执行 | 使用 cron 设置每日自动运行 |
| 多源扩展 | `config/sources.yaml` 配置，增删源无需改代码 |

---

## 前置要求

| 项目 | 说明 |
|------|------|
| **Python 3.9+** | `python3 --version` 检查 |
| **OpenAI API Key** | 用于生成摘要（完整日报流程需要） |
| **Telegram Bot** | 创建 Bot 并获取 Token（推送需要） |
| **Telegram Chat ID** | 接收日报的会话 ID |

> 未配置模型密钥时，仍可先运行 **「只测试采集」** 验证数据源与 Python 环境，见 [运行方式](#运行方式)。

---

## 快速开始

### 1. 克隆并安装

```bash
git clone https://github.com/YOUR_USERNAME/ai-daily-bot.git
cd ai-daily-bot
./install.sh
```

成功会输出 `Install complete.`，并生成 `.venv` 目录。

### 2. 配置环境变量

```bash
cp config/env.example .env
# 编辑 .env，填入下方「如何获取配置项」中的值
```

`.env` 格式（无引号、无多余空格）：

```bash
TELEGRAM_BOT_TOKEN=你的Bot_Token
TELEGRAM_CHAT_ID=你的Chat_ID
OPENAI_API_KEY=你的OpenAI_API_Key
OPENAI_MODEL=gpt-4o-mini
```

### 3. 运行日报

```bash
./scripts/ai_daily_report.sh
```

脚本会自动读取根目录 `.env`。配置正确时会采集、生成摘要并推送；仅想验证采集时见 [只测试采集](#只测试采集)。只生成摘要、不发送时：

```bash
source .venv/bin/activate
PYTHONPATH=src python -m ai_daily_bot.report --kind daily --dry-run
```

---

## 配置说明

| 变量 | 说明 |
|------|------|
| `TELEGRAM_BOT_TOKEN` | [@BotFather](https://t.me/BotFather) 创建的 Bot 的 API Token |
| `TELEGRAM_CHAT_ID` | 接收日报的会话 ID（私聊或群组） |
| `OPENAI_API_KEY` | OpenAI 或兼容接口的 API Key |
| `OPENAI_MODEL` | 模型名，默认 `gpt-4o-mini` |
| `OPENAI_BASE_URL` | 可选，默认 `https://api.openai.com/v1` |

- **`.env`**：根目录，勿提交（已在 `.gitignore`）。
- **`secrets.local`**：可选的本地密钥文件，勿提交。当环境变量仍是占位值时，程序会改用这里的真实值。
- **`config/sources.yaml`**：数据源（RSS、链接），按需增删。

---

## 如何获取配置项

**Telegram Bot Token**  
Telegram 搜 @BotFather → 发送 `/newbot` → 按提示起名 → 获得形如 `123456789:ABCdef...` 的 Token。

**Telegram Chat ID**  
1. 给 Bot 发一条消息（或把 Bot 拉进群并在群里发一条）。  
2. 浏览器打开：`https://api.telegram.org/bot<你的Token>/getUpdates`  
3. 在 JSON 中找 `"chat":{"id": 数字}`，即 Chat ID（群组多为负数）。

**OpenAI API Key**  
打开 [OpenAI API Keys](https://platform.openai.com/api-keys) 创建密钥。若使用兼容接口，同时设置 `OPENAI_BASE_URL` 和 `OPENAI_MODEL`。

---

## 运行方式

### 完整日报（需正确 .env）

每次新开终端：

```bash
cd /path/to/ai-daily-bot
./scripts/ai_daily_report.sh
```

### 只测试采集（不需模型密钥 / Telegram）

仅验证数据源与 Python 环境，直接打印采集结果：

```bash
source .venv/bin/activate
PYTHONPATH=src python -m ai_daily_bot.runner
```

会从 `config/sources.yaml` 拉取 RSS 并输出格式化条目。某个源失败或返回空列表时，错误会写到标准错误；如果最终没有任何条目，命令以非 0 退出。

完整日报脚本会先执行同一套采集，再调用模型生成摘要并发送到 Telegram。采集为空时不会继续生成日报。

---

## 定时推送

每天上海时间 9:00 起发送一次。安装命令会写入当前用户的 crontab：每小时检查一次，上海时间 9 点及之后、且当天还没发过时才执行。

```bash
./scripts/install_daily_schedule.sh
```

日志写到 `~/ai_daily.log`。上海时间 9 点之后如果当天还没发送成功，后续整点会继续补发。服务器整天都没开机时，当天不会补发。

---

## 生产部署注意事项

生产服务器要一直开机，并且能访问 RSS、Gemini 和 Telegram。当前脚本使用 `zsh`，Linux 服务器需要先安装 `zsh`，再执行 `./install.sh`。

部署前按这个顺序检查：

1. 用运行定时任务的同一个用户执行 `./install.sh`，确认 `.venv` 存在。
2. 把真实配置写进该用户可读的 `secrets.local`，权限设为 `600`。不要提交这个文件，也不要写进日志。
3. 先跑 `PYTHONPATH=src .venv/bin/python -m ai_daily_bot.report --kind daily --dry-run`，确认能生成摘要。
4. 再手动跑一次 `./scripts/ai_daily_report.sh`，确认消息发到正确的 Telegram 私聊。
5. 最后执行 `./scripts/install_daily_schedule.sh`。同一台服务器只保留这一条日报 crontab。

上线后还要注意：

- 发送时间按上海时间 9:00 判断，不依赖服务器本地时区。
- 9:00 之后如果当天还没发送成功，后续整点会补发。服务器整天都没开机时，当天不会补发。
- 摘要必须带上本次采集到的原文链接。核对失败会重试，仍失败则不发送，并尽量发出失败告警。
- 每天的采集结果和摘要会存到 `archive/`，这个目录不提交到仓库。
- 只让一台服务器发送。两台同时跑会给同一个会话发两份。
- `~/ai_daily.log` 会持续增长，需要定期轮转或清理。
- Gemini 免费额度、Telegram Token 失效、RSS 源失败，都会让当天任务失败。失败信息在 `~/ai_daily.log`。
- Token 或 API Key 泄露后，立刻在 BotFather 或 Google AI Studio 作废并更换，再更新 `secrets.local`。

---

## 工作原理

1. 执行 `scripts/ai_daily_report.sh`（手动或 cron）
2. 读取 `config/sources.yaml`，采集最近时间窗口内的 RSS 标题和链接
3. 读取 `prompts/ai_daily_prompt.md`，调用模型生成中文摘要
4. 核对摘要链接是否来自本次采集结果，通过后写入 `archive/`
5. 通过 Telegram Bot API 发送到指定会话；失败会重试，仍失败则发出告警

数据流：**采集 → 摘要 → 核对 → 存档 → Telegram**

---

## 项目结构

```
ai-daily-bot/
├── config/
│   ├── env.example    # 复制为 .env 后填写
│   └── sources.yaml   # 数据源配置
├── prompts/           # 日报/周报提示词
├── scripts/
│   ├── ai_daily_report.sh
│   └── ai_weekly_report.sh
├── src/ai_daily_bot/  # 采集、摘要、发送、运行入口
├── tools/             # 历史工具说明，当前流程不再依赖
├── docs/
├── tests/
├── install.sh
├── Makefile
└── README.md
```

---

## 常见问题

**没有 Python / `python3: command not found`？**  
安装 Python 3.9+（[python.org](https://www.python.org/downloads/) 或系统包管理器）。

**`./install.sh` 报 Permission denied？**  
执行 `chmod +x install.sh` 后再运行。

**缺少环境变量？**  
确认根目录存在 `.env`，并包含 `OPENAI_API_KEY`、`TELEGRAM_BOT_TOKEN`、`TELEGRAM_CHAT_ID`。脚本会自动读取该文件。

**收不到 Telegram 消息？**  
确认：(1) Bot 已加入目标群或与用户有过私聊；(2) `.env` 中 Token 与 Chat ID 正确。

**还没有模型密钥，想先验证项目？**  
运行「只测试采集」：`source .venv/bin/activate && PYTHONPATH=src python -m ai_daily_bot.runner`，可验证数据源与采集逻辑。

更多见 [SUPPORT.md](SUPPORT.md) 或 [Issues](https://github.com/YOUR_USERNAME/ai-daily-bot/issues)。

---

## 参与开发

```bash
make install-dev   # 可编辑安装 + 开发依赖
make lint         # ruff 检查
make format       # ruff 格式化
make test         # 测试
make test-cov     # 测试 + 覆盖率
```

详见 [CONTRIBUTING.md](CONTRIBUTING.md)。提交前建议 `make lint && make test`。

---

## 文档与许可

- [架构说明](docs/architecture.md) · [路线图](docs/roadmap.md) · [SECURITY.md](SECURITY.md)

[MIT](LICENSE)
