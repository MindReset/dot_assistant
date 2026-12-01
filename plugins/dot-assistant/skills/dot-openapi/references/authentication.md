# Authentication

## Remote MCP

Use the [Dot Assistant setup guide](https://dot.mindreset.tech/docs/service/open/assistant-setup) to connect a personal OAuth client. Enter its Client ID and Secret in your own terminal through `dot-assistant configure`. The MCP client supplies the resulting access token in the `Authorization` header.

## Direct device API requests

Use a [personal API key](https://dot.mindreset.tech/docs/service/open/get_api) or an access token from a [personal OAuth client](https://dot.mindreset.tech/docs/service/open/personal/create_oauth_client). Set the OAuth scope for the operation you need. For example, `dot.devices:read` permits listing devices.

Both credentials use the Bearer authorization header. For an API key available in the calling environment:

```bash
curl https://dot.mindreset.tech/api/authV2/open/devices \
  -H "Authorization: Bearer $DOT_API_KEY"
```

Store keys and client credentials in a secure setting for the calling environment. Keep them out of chat, logs, tool inputs, and version control. Revoke a credential if it may have been exposed.
