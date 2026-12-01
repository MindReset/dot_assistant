# Dot 助手

**语言:** [English](./README.md) | [简体中文](./README.zh-CN.md) | [日本語](./README.ja-JP.md)

[贡献指南](CONTRIBUTING.md) | [获取帮助](SUPPORT.md) | [安全报告](SECURITY.md)

![Claude Code Skill](https://img.shields.io/badge/Claude%20Code-Skill-6B46C1?style=for-the-badge)
![Codex Skill](https://img.shields.io/badge/Codex-Skill-111827?style=for-the-badge)
![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![OpenAPI 3.1](https://img.shields.io/badge/OpenAPI-3.1-2563EB?style=for-the-badge)
![MCP Ready](https://img.shields.io/badge/MCP-Ready-7C3AED?style=for-the-badge)
![License: MIT](https://img.shields.io/badge/License-MIT-16A34A?style=for-the-badge)

用你的 AI 助手操作个人 Dot 设备，管理组织的设备软件。

📚 **官方文档**: [https://dot.mindreset.tech/docs/service/open/connect-your-agent](https://dot.mindreset.tech/docs/service/open/connect-your-agent)

## 连接你的 AI 助手

按 [Dot 助手 设置指南](https://dot.mindreset.tech/docs/service/open/assistant-setup)，连接支持远程 MCP 和所需身份验证方式的 AI 助手。操作个人设备使用个人 OAuth 客户端，管理组织设备软件使用组织 OAuth 客户端。

## 什么是 Dot 助手？

Dot 助手 允许您：

- **查询 Dot 文档**：从官方文档查找答案和操作步骤。
- **控制设备内容**：在 Dot. 设备上显示文本、图像、画板 API 布局等内容
- **更新定时内容**：将文本、图像和画板 API 内容写入固定列表，按已设时间显示
- **设计画板布局**：使用独立 Canvas designer skill 构建 `windowData` 卡片、仪表盘、列表、条件和格式化
- **命名 API 内容**：为文本、图像和画板 API 内容设置任务别名，方便在任务列表中区分
- **查询设备状态**：获取设备电池、WiFi 信号和当前显示内容的实时信息
- **管理设备**：列出您的设备、获取设备 ID、切换内容
- **管理组织的设备软件**：查询项目和版本、上传草稿、发布测试版或提交正式版审核

仓库现在拆分为：

- [`dot-docs`](skills/dot-docs/SKILL.md)：查询官方文档并提供操作指引
- `dot-device-openapi`：设备操作和 API 指引
- `dot-canvas-designer`：Canvas API `windowData` 设计和布局规则
- `dot-openapi`：旧安装兼容入口
- `dot_assistant`：远程 MCP 的本机 OAuth 与文件上传辅助程序

## 产品资料与屏幕设计

| 产品 | 入口 |
| --- | --- |
| 小纸 Pico | [产品文档](https://dot.mindreset.tech/docs/read_0)、[硬件资源入口](https://github.com/MindReset/dot_open_platform/tree/main/devices/read_0)、[官方示例固件](https://github.com/MindReset/read_pico_firmware) |
| 口袋先知 Rand/0 | [产品文档](https://dot.mindreset.tech/docs/rand_0)、[局域网显示模式与浏览器示例](https://github.com/MindReset/dot_open_platform/tree/main/capabilities/rand_0_display_mode) |

[产品指南](skills/dot-device-openapi/references/products.md)简要介绍硬件与接入方式。小纸 Pico 使用固件开发路径，口袋先知显示模式使用本地连接，不能据此推定它们支持 Dot 云端 API。云端设备操作需要凭据。

Canvas 设计技能新增[内容规划](skills/dot-canvas-designer/references/content-design.md)与[墨水屏布局指导](skills/dot-canvas-designer/references/display-design.md)，涵盖信息层级、字体、图片处理、多语言及空数据、过期数据等状态。

## 安装 Agent Skill 或通过 OpenAPI 接入

### 作为 Codex 插件安装

将此仓库添加为 Codex marketplace：

```bash
codex plugin marketplace add git@github.com:MindReset/dot_assistant.git
```

然后安装插件：

```bash
codex plugin add dot-assistant@mindreset-dot-assistant
```

安装后请新建一个 Codex 线程，以便 Codex 加载插件中的 skills。

### 用于 GPT Actions 或兼容 OpenAPI 的 agent

导入 OpenAPI schema：

```text
https://raw.githubusercontent.com/MindReset/dot_assistant/main/openapi/dot-openapi.yaml
```

配置 Bearer 认证，使用 Dot. API key：

```http
Authorization: Bearer dot_app_<your_api_key>
```

公开 GPT 或会调用 Dot. API 的 agent 应包含 Dot. 隐私政策和用户协议：

- 隐私政策：[https://dot.mindreset.tech/docs/privacy](https://dot.mindreset.tech/docs/privacy)
- 用户协议：[https://dot.mindreset.tech/docs/terms](https://dot.mindreset.tech/docs/terms)

### 使用 `npx skills add` 安装（推荐）

```bash
npx skills add https://github.com/MindReset/dot_assistant.git
```

仅安装设备交互 skill：

```bash
npx skills add https://github.com/MindReset/dot_assistant.git --skill dot-device-openapi
```

仅安装 Canvas 设计 skill：

```bash
npx skills add https://github.com/MindReset/dot_assistant.git --skill dot-canvas-designer
```

### 手动安装

```bash
mkdir -p ~/.agents/skills
ln -sfn /path/to/dot_assistant/skills/dot-docs ~/.agents/skills/dot-docs
ln -sfn /path/to/dot_assistant/skills/dot-device-openapi ~/.agents/skills/dot-device-openapi
ln -sfn /path/to/dot_assistant/skills/dot-canvas-designer ~/.agents/skills/dot-canvas-designer
```

安装后请重启您的 agent。

## OpenAPI 快速开始

1. **获取 API 密钥**：按照[官方文档](https://dot.mindreset.tech/docs/service/open/get_api)操作
2. **获取设备 ID**：按照[官方文档](https://dot.mindreset.tech/docs/service/open/personal/manage-device/get_device_id)操作
3. **开始使用 API**：查看 [设备 API 参考](skills/dot-device-openapi/references/api_reference.md) 了解接口，查看 [Canvas windowData 参考](skills/dot-canvas-designer/references/windowdata.md) 了解画板布局

## Agent 兼容性

远程 MCP 的接入要求、Skill 安装和 OpenAPI 集成见 [Agent 支持](docs/agent-support.md)。

## API 概览

| 接口                                               | 方法 | 描述             |
| -------------------------------------------------- | ---- | ---------------- |
| `/api/authV2/open/devices`                         | GET  | 列出所有设备     |
| `/api/authV2/open/timezones`                       | GET  | 列出支持的时区   |
| `/api/authV2/open/device/:deviceId/status`         | GET  | 获取设备状态     |
| `/api/authV2/open/device/:deviceId/settings`       | GET  | 获取设备设置     |
| `/api/authV2/open/device/:deviceId/settings`       | POST | 更新设备设置     |
| `/api/authV2/open/device/:deviceId/next`           | POST | 切换到下一个内容 |
| `/api/authV2/open/device/:deviceId/text`           | POST | 显示文本内容     |
| `/api/authV2/open/device/:deviceId/image`          | POST | 显示图像内容     |
| `/api/authV2/open/device/:deviceId/canvas`         | POST | 显示画板内容     |
| `/api/authV2/open/device/:deviceId/tasks/:taskType` | GET  | 列出设备内容     |

## 资源

- [设备 API 参考](skills/dot-device-openapi/references/api_reference.md) - 设备交互和接口文档
- [Canvas windowData 参考](skills/dot-canvas-designer/references/windowdata.md) - 画板布局设计规则
- [Canvas 示例](skills/dot-canvas-designer/references/examples.md) - 画板 payload 示例
- [认证指南](skills/dot-device-openapi/references/authentication.md) - 如何认证请求
- [OpenAPI Schema](openapi/dot-openapi.yaml) - 可导入 Actions 和兼容 OpenAPI 的工具
- [Agent 支持](docs/agent-support.md) - 平台状态和安装方式
- [MCP 配置](docs/mcp-configs.md) - 远程 MCP 接入要求
- [安全政策](SECURITY.md) - 密钥处理和漏洞报告
- [Dot. 官方安全政策](https://dot.mindreset.tech/docs/security_policy) - 负责任披露流程
- [支持说明](SUPPORT.md) - Issue 提交指南
- [更新日志](CHANGELOG.md) - 发布记录

## 维护说明

本仓库是面向用户的 Dot. 设备控制与 Canvas 设计 skill。Dot Web 的 API 行为发生变化时，需要同步检查：

- `openapi/dot-openapi.yaml`，供 OpenAPI 兼容 agent 和 GPT Actions 使用
- `skills/dot-device-openapi`，设备操作和接口说明
- `skills/dot-canvas-designer`，Canvas API payload 设计规则
- `plugins/dot-assistant`，Codex plugin 打包内容
- `dot_assistant` 和 `pyproject.toml`，本机 OAuth 与文件上传辅助程序
- `plugin.json`、`.claude-plugin` 和 `.codebuddy-plugin`，portable plugin 元数据
- `scripts/sync_bundle.py`，同步 canonical skills、OpenAPI 和 plugin bundle
- `dot_web_docs` 中的 Dot Web 公开文档

仅内部使用的 Studio V2 实现、MongoDB 迁移和渲染排障流程应放在 `dot_internal_skill`，不要写入这个公开 package。

## 许可证

MIT 许可证 - 详见 [LICENSE](./LICENSE)。
