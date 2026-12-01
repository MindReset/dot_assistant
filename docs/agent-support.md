# Agent support

- **Marketplace.** Use `https://github.com/MindReset/dot_assistant.git` as the source in an AI client that supports GitHub Marketplace sources. [Codex installation example](../README.md#install-as-a-codex-plugin)
- **Local Agent Skills.** Clone the repository and load the skills from its `skills/` directory using your client's local installation method. [Local installation example](../README.md#install-agent-skills-from-a-local-clone)
- **Remote MCP.** Connect your personal or organization account in a client that supports Streamable HTTP with OAuth client credentials or a local HTTP header helper. You can set up MCP separately from the plugin or skills. [Remote MCP setup guide](https://dot.mindreset.tech/docs/service/open/assistant-setup)
- **OpenAPI.** Call the device API from GPT Actions or another compatible client. [OpenAPI schema](../openapi/dot-openapi.yaml)

The plugin and skills give your agent guidance for Dot documentation, device operations, and Canvas design. Install the local `dot-assistant` command if your MCP client uses a header helper or you need to upload device software from your computer. [Local helper installation](mcp-configs.md#install-the-local-helper)
