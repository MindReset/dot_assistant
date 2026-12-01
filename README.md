# Dot Assistant

**Languages:** [English](./README.md) | [简体中文](./README.zh-CN.md) | [日本語](./README.ja-JP.md)

[Contribution guide](CONTRIBUTING.md) | [Support](SUPPORT.md) | [Security](SECURITY.md)

![Claude Code Skill](https://img.shields.io/badge/Claude%20Code-Skill-6B46C1?style=for-the-badge)
![Codex Skill](https://img.shields.io/badge/Codex-Skill-111827?style=for-the-badge)
![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![OpenAPI 3.1](https://img.shields.io/badge/OpenAPI-3.1-2563EB?style=for-the-badge)
![MCP Ready](https://img.shields.io/badge/MCP-Ready-7C3AED?style=for-the-badge)
![License: MIT](https://img.shields.io/badge/License-MIT-16A34A?style=for-the-badge)

Manage your Dot devices and your organization’s device software with an AI agent.

📚 **Official Documentation**: [https://dot.mindreset.tech/docs/service/open/connect-your-agent](https://dot.mindreset.tech/docs/service/open/connect-your-agent)

## Set up with your AI agent

Follow the [Dot Assistant setup guide](https://dot.mindreset.tech/docs/service/open/assistant-setup) to connect an agent that supports remote MCP and the required authentication. Use a personal OAuth client for your devices or an organization OAuth client for your organization’s device software. For clients that run a local header helper and for uploading device software, [install the local helper from a clone](docs/mcp-configs.md#install-the-local-helper).

## What is Dot Assistant?

Dot Assistant allows you to:

- **Ask about Dot**: Find answers and step-by-step guidance in the official documentation.
- **Control device content**: Display text, images, Canvas API layouts, and other content on your Dot. devices
- **Update scheduled content**: Send Text, Image, and Canvas API content to a fixed list and keep its configured display times
- **Design Canvas layouts**: Build `windowData` cards, dashboards, list views, conditions, and formatting with a dedicated Canvas designer skill
- **Name API content**: Set a task alias for text, image, and Canvas API items so they are easy to identify
- **Query device status**: Get real-time information about device battery, WiFi signal, and current display
- **Manage devices**: List your devices, get device IDs, and switch between content
- **Manage organization device software**: Check projects and versions, upload drafts, publish test releases, and submit stable releases for review

The repository now splits responsibilities into:

- [`dot-docs`](skills/dot-docs/SKILL.md): official documentation lookup and guidance
- `dot-device-openapi`: device operations and API guidance
- `dot-canvas-designer`: Canvas API `windowData` design and layout guidance
- `dot-openapi`: compatibility router for older installs
- `dot_assistant`: local OAuth and file upload helper for the remote MCP

## Products and display design

| Product | Start here |
| --- | --- |
| Read Pico | [Product docs](https://dot.mindreset.tech/docs/read_0), [hardware resource entry](https://github.com/MindReset/dot_open_platform/tree/main/devices/read_0), [official demo firmware](https://github.com/MindReset/read_pico_firmware) |
| Rand/0 (口袋先知) | [Product docs](https://dot.mindreset.tech/docs/rand_0), [local Display Mode and browser example](https://github.com/MindReset/dot_open_platform/tree/main/capabilities/rand_0_display_mode) |

See the [product guide](skills/dot-device-openapi/references/products.md) for hardware summaries and integration boundaries. These product resources do not imply Dot cloud API support. Credentials are required for cloud device operations.

The Canvas designer includes [content planning](skills/dot-canvas-designer/references/content-design.md) and [e-paper layout guidance](skills/dot-canvas-designer/references/display-design.md): information hierarchy, typography, image treatment, localization, and empty or stale states.

## Install Agent Skills or connect through OpenAPI

### Install as a Codex plugin

Use the GitHub repository as the Marketplace source. For Codex, add the source and install the plugin.

```bash
codex plugin marketplace add https://github.com/MindReset/dot_assistant.git
codex plugin add dot-assistant@mindreset-dot-assistant
```

Start a new Codex thread after installation so Codex can load the plugin's skills.

### Install Agent Skills from a local clone

For a client without Marketplace that supports local Agent Skills, clone the repository and load the skills you need from `skills/`. The example below uses the `~/.agents/skills` directory. Follow your client's instructions if it uses another directory.

```bash
git clone https://github.com/MindReset/dot_assistant.git
cd dot_assistant
mkdir -p ~/.agents/skills
ln -sfn "$PWD/skills/dot-docs" ~/.agents/skills/dot-docs
ln -sfn "$PWD/skills/dot-device-openapi" ~/.agents/skills/dot-device-openapi
ln -sfn "$PWD/skills/dot-canvas-designer" ~/.agents/skills/dot-canvas-designer
```

Restart your agent so it can load the skills.

### Use with GPT Actions or OpenAPI-compatible agents

Import the OpenAPI schema:

```text
https://raw.githubusercontent.com/MindReset/dot_assistant/main/openapi/dot-openapi.yaml
```

Configure Bearer authentication with a Dot. API key:

```http
Authorization: Bearer dot_app_<your_api_key>
```

Public GPTs or agents that call Dot. APIs should include the Dot. privacy policy and terms:

- Privacy Policy: [https://dot.mindreset.tech/docs/privacy](https://dot.mindreset.tech/docs/privacy)
- Terms of Service: [https://dot.mindreset.tech/docs/terms](https://dot.mindreset.tech/docs/terms)

## OpenAPI quick start

1. **Get your API key**: Follow the [official documentation](https://dot.mindreset.tech/docs/service/open/get_api)
2. **Get your device ID**: Follow the [official documentation](https://dot.mindreset.tech/docs/service/open/personal/manage-device/get_device_id)
3. **Start using the API**: See [Device API Reference](skills/dot-device-openapi/references/api_reference.md) for endpoints and [Canvas windowData Reference](skills/dot-canvas-designer/references/windowdata.md) for Canvas layout design

## Agent compatibility

See [Agent support](docs/agent-support.md) for remote MCP requirements, skill installation routes, and OpenAPI integrations.

## API Overview

| Endpoint                                           | Method | Description            |
| -------------------------------------------------- | ------ | ---------------------- |
| `/api/authV2/open/devices`                         | GET    | List all your devices  |
| `/api/authV2/open/timezones`                       | GET    | List supported timezones |
| `/api/authV2/open/device/:deviceId/status`         | GET    | Get device status      |
| `/api/authV2/open/device/:deviceId/settings`       | GET    | Get device settings    |
| `/api/authV2/open/device/:deviceId/settings`       | POST   | Update device settings |
| `/api/authV2/open/device/:deviceId/next`           | POST   | Switch to next content |
| `/api/authV2/open/device/:deviceId/text`           | POST   | Display text content   |
| `/api/authV2/open/device/:deviceId/image`          | POST   | Display image content  |
| `/api/authV2/open/device/:deviceId/canvas`         | POST   | Display canvas content |
| `/api/authV2/open/device/:deviceId/tasks/:taskType` | GET    | List device content      |

## Resources

- [Device API Reference](skills/dot-device-openapi/references/api_reference.md) - Device interaction and endpoint documentation
- [Canvas windowData Reference](skills/dot-canvas-designer/references/windowdata.md) - Canvas layout design rules
- [Canvas Examples](skills/dot-canvas-designer/references/examples.md) - Example Canvas payloads
- [Authentication](skills/dot-device-openapi/references/authentication.md) - How to authenticate requests
- [OpenAPI Schema](openapi/dot-openapi.yaml) - Importable schema for Actions and OpenAPI-compatible tools
- [Agent support](docs/agent-support.md) - Platform status and installation routes
- [MCP configuration](docs/mcp-configs.md) - Remote MCP connection requirements
- [Security Policy](SECURITY.md) - Credential handling and vulnerability reporting
- [Official Dot. Security Policy](https://dot.mindreset.tech/docs/security_policy) - Responsible disclosure process
- [Support](SUPPORT.md) - Issue reporting guidance
- [Changelog](CHANGELOG.md) - Release notes

## Maintainer Notes

This repository is the public, user-facing skill package for Dot. device control and Canvas design. When Dot Web changes API behavior, keep these surfaces aligned:

- `openapi/dot-openapi.yaml` for OpenAPI-compatible agents and GPT Actions
- `skills/dot-device-openapi` for device operations and endpoint guidance
- `skills/dot-canvas-designer` for Canvas API payload design rules
- `plugins/dot-assistant` for Codex plugin packaging
- `dot_assistant` and `pyproject.toml` for the local OAuth and upload helper
- `plugin.json`, `.claude-plugin`, and `.codebuddy-plugin` for portable plugin metadata
- `scripts/sync_bundle.py` to keep the plugin bundle aligned with canonical skills and OpenAPI content
- Dot Web public docs under `dot_web_docs`

Internal-only Studio V2 implementation, MongoDB migration, and render-debugging workflows belong in `dot_internal_skill`, not this public package.

## License

MIT License - see [LICENSE](./LICENSE) for details.
