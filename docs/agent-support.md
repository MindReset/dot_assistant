# Agent support

- [Connect through remote MCP](https://dot.mindreset.tech/docs/service/open/assistant-setup) in an AI client that supports Streamable HTTP with OAuth client credentials or a local HTTP header helper. The setup guide includes a Codex example.
- [Install Agent Skills](../README.md#install-agent-skills-or-connect-through-openapi) to give your agent guidance for Dot documentation lookup, device operations, and Canvas design. The repository includes installer metadata for Codex, Claude Code, and CodeBuddy. Other clients can use their supported Agent Skills installation method.
- [Import the OpenAPI schema](../openapi/dot-openapi.yaml) into GPT Actions or another compatible client to call the device API.

The remote MCP advertises tools for the connected personal or organization account. Select an integration based on what your client supports and where it runs. Use the local `dot-assistant` helper to configure credentials and upload device software files from your computer.
