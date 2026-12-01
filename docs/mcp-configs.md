# Remote MCP configuration

Connect your AI agent to Dot Assistant to operate your Dot devices or manage your organization’s device software. The [setup guide](https://dot.mindreset.tech/docs/service/open/assistant-setup) covers local credentials, a client configuration example, and uploads.

- **Server URL:** `https://dot.mindreset.tech/api/assistant/mcp`
- **Transport:** Streamable HTTP
- **Authorization:** Use a personal or an organization OAuth client to exchange credentials for an access token bound to the server URL. A compatible client can run `dot-assistant headers --profile PROFILE` to get the `Authorization` header. Choose a separate profile for each account.

## Install the local helper

On macOS or Linux, use Python 3.10 or later, Git, and `pipx`.

```bash
git clone https://github.com/MindReset/dot_assistant.git
cd dot_assistant
pipx install --python python3 .
dot-assistant --help
```

If you already have a local clone, run the install command from that directory. If `dot-assistant` is missing from your PATH, run `pipx ensurepath` and open a new terminal.

## Verify the connection

After connecting, list your devices with `dot_list_devices` or your organization’s software projects with `dot_org_list_projects`. The available tools follow the connected account and its permissions. If you installed Agent Skills from this repository, configure the connection in your AI client as well.

For organization uploads, run `dot-assistant upload` from the project directory. The helper sends the files directly to signed upload addresses. Publishing a test release or submitting a stable release for review is a separate action.

For personal device API requests, see [Authentication](../skills/dot-device-openapi/references/authentication.md) or import the [OpenAPI schema](../openapi/dot-openapi.yaml) in a compatible client.
