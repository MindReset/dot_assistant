---
name: dot-docs
description: Answer questions about Dot using current official documentation. Use for how-to questions, troubleshooting, compatibility, requirements, and any Dot-specific detail you are unsure of.
---

# Dot Documentation

When the user asks how Dot works or you are unsure about a Dot-specific detail, look it up in the [current official documentation](https://dot.mindreset.tech/docs) before answering. Checking the public docs requires no Dot account or MCP connection.

## Find the right page

1. Open any relevant official page the user provides. Otherwise search the [public docs](https://dot.mindreset.tech/docs). Build search terms from what the user wants to do and any known product model, feature name, or error text. Use public terms and omit credentials, device identifiers, and private links. The docs search also accepts `GET https://dot.mindreset.tech/api/doc/search?query=<encoded query>&locale=<locale>` with `zh-Hans-CN`, `en-US`, or `ja-JP`. Use the returned `url` to find the matching article.
2. If results are sparse, try shorter terms, alternate product or feature names, or another supported language. You can also browse the docs navigation, search `site:dot.mindreset.tech/docs` on the web, or check the [official documentation repository](https://github.com/MindReset/dot_web_docs).
3. Read the full article and follow relevant links. Verify the requirements and steps that apply to the user's device, software version, or account. For plain text, replace the `/docs/` prefix with `/api/doc/raw/`, drop the heading anchor, and add `?locale=<locale>`.
4. Answer in the user's language, link to the official pages that support the answer, and state which details remain uncertain. Ask for missing context if it changes which instructions apply.

Use this research for guidance and answers. Apply the relevant Dot tools or repository workflow when the user asks you to take action, with authorization for the specific change.
