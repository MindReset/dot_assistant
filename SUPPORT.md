# Support

## Getting Help

Use the official Dot. documentation first:

```text
https://dot.mindreset.tech/docs/service/open/connect-your-agent
```

For security-sensitive issues, follow the official responsible disclosure policy and email
`security@mindreset.tech`:

```text
https://dot.mindreset.tech/docs/security_policy
```

For repository issues, feature requests, or documentation fixes, open an issue:

```text
https://github.com/MindReset/dot_assistant/issues
```

## Before Opening an Issue

Please include:

- The MCP tool, helper command, or agent you are using
- Your operating system and Python version
- The command you ran, with credentials and device IDs removed
- The HTTP status code and error response, if any
- Whether the matching Text API, Image API, or Canvas API item already exists in the selected loop or fixed list, and which `taskType` was sent
- For fixed content, its configured times and whether the next scheduled refresh has occurred; `refreshNow` does not refresh fixed content immediately

For MCP issues, include the agent version and how it supplies the OAuth access token. For upload issues, include the stage that failed and the upload ID if available.

## Sensitive Data

Never paste:

- `DOT_API_KEY` values
- OAuth client secrets, bearer tokens, or signed upload URLs
- Full device serial numbers
- Private image URLs
- Personal content rendered on your Dot. device

## Scope

This repository covers the Dot Assistant helper, skills, OpenAPI schema, and
agent plugin metadata. For account, billing, device hardware, or Dot. App issues, use the official Dot. support
channels from:

```text
https://dot.mindreset.tech
```
