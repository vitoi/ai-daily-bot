# Changelog

本项目的所有重要变更都会记录在此文件中。

格式基于 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/)。

## [Unreleased]

### Changed

- 日报/周报改为直接调用模型接口和 Telegram Bot API，不再依赖 OpenClaw 网关
- 修复失效 RSS，采集失败时明确报错

## [0.1.0] - 2026-03-15

### Added

- 多源 RSS 与自定义 URL 配置（`config/sources.yaml`）
- 日报脚本 `scripts/ai_daily_report.sh` 与 OpenClaw 集成
- 周报脚本 `scripts/ai_weekly_report.sh`
- Python 模块：采集（collector）、格式化（formatter）、运行入口（runner）
- CI：ruff 检查与 pytest 测试
- 社区文件：CONTRIBUTING、SECURITY、CODE_OF_CONDUCT、Issue/PR 模板、Dependabot
