---
name: dot-device-openapi
description: Interact with Dot. devices through OpenAPI - list devices, check status, switch content, and send Text/Image/Canvas API payloads.
---

# Dot Device OpenAPI and MCP

Use this skill when the user wants to operate a Dot. device:

- List devices or find a device ID
- Check device status
- Read or update device settings
- Switch to the next content
- Send Text API content
- Send Image API content
- Send an already-designed Canvas API payload
- List loop or fixed tasks on a device

If the user asks to design a custom Canvas card, dashboard, or `windowData` layout, use `dot-canvas-designer` first, then return here only when the user wants to send it to a device.

For usage questions or uncertain compatibility, consult the [official online docs](https://dot.mindreset.tech/docs) before answering. Use `dot-docs` for document lookup and guidance.

## Product Routing

Read [products.md](references/products.md) before choosing an integration for Read Pico or Rand/0, or when the user asks for hardware resources. Read Pico development uses its official firmware repository. Rand/0 Display Mode uses a local image protocol. Keep those routes separate from Dot cloud credentials and device API requests.

## Dot Assistant remote MCP

Use the [Dot Assistant connection guide](https://dot.mindreset.tech/docs/service/open/assistant-setup) to connect if the user's remote MCP is missing. Discover the tools available to the connected personal account:

- Read-only: `dot_list_devices`, `dot_get_device_status`, `dot_get_device_settings`, `dot_list_timezones`, `dot_validate_canvas`
- Device-changing: `dot_update_device_settings`, `dot_switch_next_content`, `dot_send_text`, `dot_send_image`, `dot_send_canvas`
- Content Studio: `dot_list_studio_recommendations`, `dot_list_studio_collection_content`, `dot_search_studio_content`, `dot_browse_studio_category`, `dot_get_studio_content`, `dot_upload_studio_image`
- Content management: `dot_list_device_content`, `dot_add_device_content`, `dot_update_device_content_settings`, `dot_update_fixed_content_schedule`, `dot_order_loop_content`, `dot_delete_device_content`, `dot_display_device_content`

For content management, read [Manage device content](https://dot.mindreset.tech/docs/service/open/personal/manage-device/content). Read the list before writing and use its latest revision and the selected task key. The list returns each item’s readable configs. After a conflict, read the list again. Personal OAuth writes need `dot.device.tasks:write`. Confirm the exact item before deleting it.

To choose a saved third-party profile, call `dot_get_studio_content` with `includeProfiles: true`, or use the content details API with `?includeProfiles=true`. Find the profile by name in `savedConnections.profiles` and pass its ID as `connection.profileId` with `mode: "profile"`.

The connected client handles OAuth credentials. Ask the user to enter them in their own terminal. Before sending content, identify the device and matching loop or fixed task. If a write result is uncertain, check the device or task state before trying again.

## Direct OpenAPI requirements

- Base URL: `https://dot.mindreset.tech`
- Authentication: `Authorization: Bearer <credential>` with a personal API key or device-scoped OAuth access token.
- Source credentials from the caller’s secure environment. Never ask the user to paste a key or token into chat.
- Device ID source: ask the user, list devices, or use the ID the user provides.
- Rate limits and retry behavior: [API rate limits](https://dot.mindreset.tech/docs/service/open/rate_limits).

Successful POST control endpoints (`next`, `text`, `image`, `canvas`) return a JSON object with a top-level `message` field. Do not expect a legacy `{ code, message, result }` wrapper.

## Workflow

1. Confirm the caller's authorization and the device ID.
2. For Text API, Image API, or Canvas API writes, find the matching content in the selected loop or fixed list. If it is missing and the user wants it added, use the content management workflow. Use `taskType: "fixed"` for fixed content. Omitting `taskType` selects the loop list. Read that list to find the `taskKey`.
3. Pick the endpoint:
   - Text display: `POST /api/authV2/open/device/:deviceId/text`
   - Image display: `POST /api/authV2/open/device/:deviceId/image`
   - Canvas display: `POST /api/authV2/open/device/:deviceId/canvas`
   - Device status: `GET /api/authV2/open/device/:deviceId/status`
   - Device settings: `GET /api/authV2/open/device/:deviceId/settings`
   - Update device settings: `POST /api/authV2/open/device/:deviceId/settings`
   - Timezone list: `GET /api/authV2/open/timezones`
   - Device list: `GET /api/authV2/open/devices`
   - Next content: `POST /api/authV2/open/device/:deviceId/next`
   - Device content list: `GET /api/authV2/open/device/:deviceId/tasks/:taskType`
4. Always include `Content-Type: application/json` for POST requests.

## Request Notes

For Text API, parameters include `taskType`, `refreshNow`, `taskKey`, `taskAlias`, `title`, `message`, `signature`, `icon`, `link`, and `styles`.

For Image API, parameters include `taskType`, `refreshNow`, `taskKey`, `taskAlias`, `image`, `link`, `border`, `ditherType`, and `ditherKernel`.

For Canvas API sending, parameters include `taskType`, `refreshNow`, `taskKey`, `taskAlias`, `data`, `windowData`, `layoutFull`, `link`, and `border`. Build or revise `windowData` with `dot-canvas-designer`. Set the target list with top-level `taskType`, outside `data`.

For all three content APIs, `taskKey` selects a matching API item only within `taskType`; other lists are not searched. Without `taskKey`, update the first matching API item in that list. Fixed updates preserve the configured times and display at the next scheduled refresh, including when the item is already displayed. `refreshNow` is ignored for fixed content. Do not promise an immediate fixed-content display or issue a separate next-content command to force it.

For device settings, parameters include `alias`, `location`, `timezone`, `interval`, and `sleep`. Timezones must be one of the keys returned by `GET /api/authV2/open/timezones`. Intervals must use whole-minute multiples and cannot exceed 43,200,000 ms (12 hours). Minimums are model-specific: Quote/0 and Quote/1 use 60,000 ms in both power modes; Rand/0 uses 900,000 ms on external power and 3,600,000 ms on battery; ZenMeasure M401 uses 60,000 ms on external power and 1,800,000 ms on battery. These limits apply to automatic switching, not manual refresh. The battery interval controls automatic wake and content refresh timing. `sleep.start` and `sleep.end` use local `HH:mm` time in the device timezone, and an end time earlier than start means the next day.

For Text API, Image API, and Canvas API, use top-level `taskAlias` when the user wants a human-readable task-list name. Omit `taskAlias` to keep the existing task name. Send `taskAlias: ""` or `taskAlias: null` only when the user explicitly wants to clear the name. Never put `taskAlias` inside Canvas `data`.

## References

- `references/authentication.md`
- `references/api_reference.md`
- OpenAPI schema: `../../openapi/dot-openapi.yaml`
