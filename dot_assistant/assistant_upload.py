"""Send project software to Dot's signed upload targets from this computer."""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import logging
import os
import re
import stat
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

from . import DotError
from .assistant import NoRedirect, Profile, exchange_token

ARTIFACTS = {"archive": (".tgz", ".tar.gz"), "merged": (".bin",), "ota": (".bin",), "updater": (".bin",)}
LOCALES = {"zh-Hans-CN", "en-US", "ja-JP"}
MAX_ARTIFACT_BYTES = 32 * 1024 * 1024
OBJECT_ID = re.compile(r"[a-fA-F0-9]{24}\Z")
VERSION = re.compile(r"[0-9][a-zA-Z0-9.+-]{0,30}\Z")
STATES = ("draft", "pending", "published", "rejected", "disabled", "revoked")
UPLOAD_HOST = "os.mindreset.tech"
LEGACY_COS_HOST = re.compile(r"[a-z0-9-]+\.cos\.[a-z0-9-]+\.myqcloud\.com\Z")
SOFTWARE_ERROR = re.compile(r"ORGANIZATION_[A-Z0-9_]{1,80}\Z")


def required_id(value: object) -> str:
    if not isinstance(value, str) or not OBJECT_ID.fullmatch(value):
        raise DotError("Use a valid project, version, or upload ID from Dot.")
    return value.lower()


def read_workspace_file(input_path: Path, limit: int) -> tuple[str, bytes]:
    try:
        path = input_path.resolve(strict=True)
        if not path.is_relative_to(Path.cwd().resolve()):
            raise DotError("Upload files must be inside the current project directory.")
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as file:
            info = os.fstat(file.fileno())
            if not stat.S_ISREG(info.st_mode):
                raise DotError("Choose a regular file in the project directory.")
            if info.st_size > limit:
                raise DotError("A selected file exceeds the supported size.")
            data = file.read(limit + 1)
    except (OSError, RuntimeError) as error:
        raise DotError("Could not read a selected file in the project directory.") from error
    if not data or len(data) > limit:
        raise DotError("A selected file is empty or exceeds the supported size.")
    return path.name, data


def build_upload(args: argparse.Namespace) -> tuple[dict, dict[str, bytes]]:
    if not args.firmware_id or not args.version or not args.channel:
        raise DotError("Specify the firmware ID, software version, and release channel.")
    if not VERSION.fullmatch(args.version):
        raise DotError("Use a valid software version of up to 31 characters.")
    body = {
        "firmwareId": required_id(args.firmware_id),
        "version": args.version,
        "status": args.channel,
        "artifacts": {},
    }
    files = {}
    for kind, extensions in ARTIFACTS.items():
        file = getattr(args, kind)
        if file is None:
            continue
        name, data = read_workspace_file(file, MAX_ARTIFACT_BYTES)
        if not name.lower().endswith(extensions):
            raise DotError(f"A {kind} file must end in {' or '.join(extensions)}.")
        body["artifacts"][kind] = {"name": name, "size": len(data), "sha256": hashlib.sha256(data).hexdigest()}
        files[kind] = data
    if args.revision_version_id or args.review_id or args.retain_file:
        if not args.revision_version_id or not args.review_id or args.channel != "RELEASED":
            raise DotError("Resubmission needs the rejected version ID, review ID, and RELEASED channel.")
        try:
            review_id = str(uuid.UUID(args.review_id))
        except ValueError as error:
            raise DotError("Use the review ID returned by Dot.") from error
        body["revision"] = {
            "versionId": required_id(args.revision_version_id),
            "reviewId": review_id,
            "retainFiles": list(dict.fromkeys(args.retain_file)),
        }
    if not {"archive", "merged", "ota", "package"}.intersection(files.keys() | set(args.retain_file)):
        raise DotError("Upload or retain at least one combined flash package, split flash package, or main application package.")
    if args.release_notes is not None:
        _, data = read_workspace_file(args.release_notes, 512 * 1024)
        try:
            notes = json.loads(data)
        except (ValueError, UnicodeError) as error:
            raise DotError("Release notes must be a JSON object with language and text pairs.") from error
        if not isinstance(notes, dict) or any(
            key not in LOCALES or not isinstance(value, str) for key, value in notes.items()
        ):
            raise DotError("Use zh-Hans-CN, en-US, and ja-JP language keys with text values in release notes.")
        body["releaseNotes"] = notes
    return body, files


def put_artifact(target: object, data: bytes) -> None:
    if not isinstance(target, dict) or not isinstance(target.get("url"), str):
        raise DotError("Dot returned an invalid signed upload target.")
    url = target["url"]
    try:
        parsed = urllib.parse.urlsplit(url)
        valid_url = (
            parsed.scheme == "https"
            and (parsed.hostname == UPLOAD_HOST or LEGACY_COS_HOST.fullmatch(parsed.hostname or ""))
            and parsed.port in (None, 443)
            and parsed.username is None
            and parsed.password is None
            and not parsed.fragment
            and bool(parsed.query)
        )
    except ValueError:
        valid_url = False
    if not valid_url or not url.isascii() or not url.isprintable() or target.get("headers") != {"x-cos-acl": "private"}:
        raise DotError("Dot returned an invalid signed upload target.")
    request = urllib.request.Request(
        url,
        data=data,
        method="PUT",
        headers={"x-cos-acl": "private", "Content-Length": str(len(data))},
    )
    try:
        with urllib.request.build_opener(NoRedirect()).open(request, timeout=180) as response:
            if not 200 <= response.status < 300:
                raise DotError("The object storage service did not accept the file.")
    except urllib.error.HTTPError as error:
        error.close()
        raise DotError(f"The object storage service did not accept the file (HTTP {error.code}).") from error
    except (OSError, ValueError) as error:
        raise DotError("Could not finish transferring the file to object storage.") from error


def tool_object(result, tool: str) -> dict:
    data = result.structured_content
    if data is None and len(result.content) == 1 and isinstance(getattr(result.content[0], "text", None), str):
        try:
            data = json.loads(result.content[0].text)
        except ValueError:
            pass
    if result.is_error:
        code = data.get("code") if isinstance(data, dict) else None
        if isinstance(code, str) and SOFTWARE_ERROR.fullmatch(code):
            raise DotError(f"Dot rejected {tool} ({code}).")
        raise DotError(f"Dot rejected {tool}.")
    if not isinstance(data, dict):
        raise DotError(f"Dot returned an invalid response for {tool}.")
    return data


async def complete_upload(call, upload_id: str) -> dict:
    try:
        result = await call("dot_org_complete_upload", {"uploadId": upload_id})
        version = result.get("version")
        state = result.get("state")
        if not isinstance(version, str) or not VERSION.fullmatch(version) or state not in STATES:
            raise DotError("Dot returned an invalid upload receipt.")
        return {"uploadId": upload_id, "id": required_id(result.get("id")), "version": version, "state": state}
    except DotError as error:
        raise DotError(f"{error} Upload ID: {upload_id}. Use --upload-id to confirm the same upload.") from error


async def upload_files(call, body: dict, files: dict[str, bytes]) -> dict:
    pending = await call("dot_org_prepare_upload", body)
    upload_id = required_id(pending.get("uploadId"))
    print(f"Prepared upload {upload_id}.", file=sys.stderr, flush=True)
    targets = pending.get("uploads")
    try:
        if not isinstance(targets, dict) or targets.keys() != files.keys():
            raise DotError("Dot returned upload targets that do not match the selected files.")
        for kind, data in files.items():
            await asyncio.to_thread(put_artifact, targets[kind], data)
    except DotError as error:
        raise DotError(f"{error} Upload ID: {upload_id}. Check the file transfer before confirming.") from error
    return await complete_upload(call, upload_id)


async def upload_remote(profile: Profile, token: str, upload_id: str | None, body: dict, files: dict) -> dict:
    from httpx2 import AsyncClient
    from mcp import ClientSession
    from mcp.client.streamable_http import streamable_http_client

    # The dependency's transport errors may contain response URLs.
    logger = logging.getLogger("mcp")
    previous_level = logger.level
    logger.setLevel(logging.CRITICAL + 1)
    receipt = None
    known_error = None
    try:
        async with (
            AsyncClient(headers={"Authorization": f"Bearer {token}"}, timeout=180) as client,
            streamable_http_client(profile.resource, http_client=client, terminate_on_close=False) as streams,
            ClientSession(*streams[:2]) as session,
        ):
            await session.initialize()

            async def call(tool: str, arguments: dict) -> dict:
                try:
                    result = await session.call_tool(tool, arguments)
                except Exception:
                    raise DotError(f"The MCP connection failed while calling {tool}.") from None
                return tool_object(result, tool)

            try:
                if upload_id:
                    receipt = await complete_upload(call, upload_id)
                else:
                    receipt = await upload_files(call, body, files)
            except DotError as error:
                known_error = error
    except Exception:
        if known_error is None and receipt is None:
            raise DotError("Could not finish the connection to the Dot Assistant MCP service.") from None
    finally:
        logger.setLevel(previous_level)
    if known_error is not None:
        raise known_error
    return receipt


def run_upload(profile: Profile, args: argparse.Namespace) -> dict:
    if profile.account != "organization":
        raise DotError("Software uploads require an organization profile.")
    if args.upload_id:
        if any(
            getattr(args, key)
            for key in ("firmware_id", "version", "channel", "release_notes", "revision_version_id", "review_id", "retain_file", *ARTIFACTS)
        ):
            raise DotError("Use --upload-id with the profile alone when confirming an existing upload.")
        upload_id, body, files = required_id(args.upload_id), {}, {}
    else:
        body, files = build_upload(args)
        upload_id = None
    try:
        return asyncio.run(upload_remote(profile, exchange_token(profile), upload_id, body, files))
    except ImportError as error:
        raise DotError("Update the Dot Assistant installation to use the supported MCP client.") from error
