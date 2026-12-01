"""Local credentials and commands for Dot Assistant's remote MCP server."""

from __future__ import annotations

import argparse
import base64
import getpass
import json
import os
import re
import stat
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import warnings
from dataclasses import dataclass
from pathlib import Path

from . import BASE_URL, DEFAULT_TIMEOUT_SECONDS, DotError

CANARY_URL = "https://canary-dot.mindreset.tech"
MCP_PATH = "/api/assistant/mcp"
SCOPES = {
    "personal": (
        "dot.devices:read",
        "dot.device.status:read",
        "dot.device.tasks:read",
        "dot.device.settings:read",
        "dot.device.settings:write",
        "dot.device.content:write",
    ),
    "organization": ("organization:access",),
}
TASK_MANAGEMENT_SCOPE = "dot.device.tasks:write"
PROFILE_NAME = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}\Z")
BEARER_TOKEN = re.compile(r"[a-zA-Z0-9._~+/-]+=*\Z")


@dataclass(frozen=True, repr=False)
class Profile:
    account: str
    client_id: str
    client_secret: str
    canary: bool = False
    manage_tasks: bool = False

    @property
    def origin(self) -> str:
        return CANARY_URL if self.canary else BASE_URL

    @property
    def resource(self) -> str:
        return self.origin + MCP_PATH


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def profile_path(name: str) -> Path:
    if not PROFILE_NAME.fullmatch(name):
        raise DotError("Use a profile name of 1–64 letters, digits, dashes, or underscores.")
    if os.name != "posix":
        raise DotError("Dot Assistant's private profile storage requires macOS or Linux.")
    directory = Path.home() / ".config" / "dot-assistant"
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    info = directory.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise DotError("The Dot Assistant profile directory must be a private directory you own (mode 0700).")
    return directory / f"{name}.json"


def validate_credential(value: object) -> bool:
    return isinstance(value, str) and 0 < len(value) <= 4096 and value.isprintable()


def configure(name: str, account: str, canary: bool, manage_tasks: bool = False) -> None:
    if manage_tasks and account != "personal":
        raise DotError("Task management requires a personal account.")
    path = profile_path(name)
    if path.exists():
        raise DotError("That profile already exists. Use another profile name for the new credentials.")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", getpass.GetPassWarning)
            client_id = getpass.getpass("Dot Client ID: ").strip()
            client_secret = getpass.getpass("Dot Client Secret: ").strip()
    except (getpass.GetPassWarning, EOFError) as error:
        raise DotError("Open an interactive terminal with hidden input to configure Dot Assistant.") from error
    if not all(validate_credential(value) for value in (client_id, client_secret)):
        raise DotError("Enter a valid Client ID and Client Secret.")
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False, encoding="utf-8") as profile:
            temporary = Path(profile.name)
            json.dump(
                {
                    "account": account,
                    "client_id": client_id,
                    "client_secret": client_secret,
                    "canary": canary,
                    **({"manage_tasks": True} if manage_tasks else {}),
                },
                profile,
            )
        try:
            os.link(temporary, path)
        except FileExistsError as error:
            raise DotError("That profile already exists. Use another profile name for the new credentials.") from error
    finally:
        if temporary is not None:
            temporary.unlink()
    print(f"Saved Dot Assistant profile {name}.")


def read_profile(name: str) -> Profile:
    path = profile_path(name)
    try:
        descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError as error:
        raise DotError("Profile not found. Run dot-assistant configure first.") from error
    except OSError as error:
        raise DotError("Could not open the private Dot Assistant profile.") from error
    with os.fdopen(descriptor, "rb") as profile:
        info = os.fstat(profile.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
            raise DotError("The Dot Assistant profile must be a private file you own (mode 0600).")
        try:
            data = json.loads(profile.read(64 * 1024))
        except (ValueError, UnicodeError) as error:
            raise DotError("The Dot Assistant profile is invalid.") from error
    if (
        not isinstance(data, dict)
        or data.get("account") not in tuple(SCOPES)
        or not validate_credential(data.get("client_id"))
        or not validate_credential(data.get("client_secret"))
        or type(data.get("canary", False)) is not bool
        or type(data.get("manage_tasks", False)) is not bool
        or (data.get("manage_tasks") and data.get("account") != "personal")
    ):
        raise DotError("The Dot Assistant profile is invalid.")
    return Profile(data["account"], data["client_id"], data["client_secret"], data.get("canary", False), data.get("manage_tasks", False))


def exchange_token(profile: Profile) -> str:
    scopes = SCOPES[profile.account]
    if profile.manage_tasks:
        scopes = (*scopes, TASK_MANAGEMENT_SCOPE)
    credentials = ":".join(urllib.parse.quote_plus(value) for value in (profile.client_id, profile.client_secret))
    authorization = base64.b64encode(credentials.encode("ascii")).decode("ascii")
    request = urllib.request.Request(
        profile.origin + "/api/authV2/oauth2/token",
        data=urllib.parse.urlencode({
            "grant_type": "client_credentials",
            "resource": profile.resource,
            "scope": " ".join(scopes),
        }).encode("ascii"),
        headers={
            "Accept": "application/json",
            "Authorization": f"Basic {authorization}",
            "Content-Type": "application/x-www-form-urlencoded",
        },
        method="POST",
    )
    try:
        with urllib.request.build_opener(NoRedirect()).open(request, timeout=DEFAULT_TIMEOUT_SECONDS) as response:
            payload = json.loads(response.read(64 * 1024))
    except urllib.error.HTTPError as error:
        error.close()
        raise DotError(f"Dot rejected the OAuth token request (HTTP {error.code}). Check the profile credentials.") from error
    except OSError as error:
        raise DotError("Could not reach Dot to exchange the client credentials.") from error
    except (ValueError, UnicodeError) as error:
        raise DotError("Dot returned an invalid OAuth token response.") from error
    if not isinstance(payload, dict):
        raise DotError("Dot returned an invalid OAuth token response.")
    token = payload.get("access_token")
    token_type = payload.get("token_type")
    scope = payload.get("scope")
    if (
        not isinstance(token, str)
        or not BEARER_TOKEN.fullmatch(token)
        or not isinstance(token_type, str)
        or token_type.lower() != "bearer"
        or not isinstance(scope, str)
        or set(scope.split()) != set(scopes)
    ):
        raise DotError("Dot returned an OAuth token with unexpected permissions or format.")
    return token


def main() -> None:
    from .assistant_upload import ARTIFACTS, run_upload

    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    configuration = commands.add_parser("configure", help="Save Dot credentials in a private local profile.")
    configuration.add_argument("--profile", required=True)
    configuration.add_argument("--account", required=True, choices=SCOPES)
    configuration.add_argument("--canary", action="store_true", help="Use Dot's canary environment.")
    configuration.add_argument("--manage-tasks", action="store_true", help="Request permission to manage personal device content.")
    headers = commands.add_parser("headers", help="Supply the Authorization header to an MCP client.")
    headers.add_argument("--profile", required=True)
    upload = commands.add_parser("upload", help="Upload organization software from the current project directory.")
    upload.add_argument("--profile", required=True)
    upload.add_argument("--firmware-id")
    upload.add_argument("--version")
    upload.add_argument("--channel", choices=("ALPHA", "TESTING", "RELEASED"))
    for kind in ARTIFACTS:
        upload.add_argument(f"--{kind}", type=Path)
    upload.add_argument("--release-notes", type=Path, metavar="JSON_PATH")
    upload.add_argument("--revision-version-id")
    upload.add_argument("--review-id")
    upload.add_argument("--retain-file", action="append", choices=(*ARTIFACTS, "package"), default=[])
    upload.add_argument("--upload-id", help="Confirm an existing upload whose files have already been sent.")
    args = parser.parse_args()
    try:
        if args.command == "configure":
            configure(args.profile, args.account, args.canary, args.manage_tasks)
            return
        profile = read_profile(args.profile)
        if args.command == "headers":
            print(json.dumps({"Authorization": "Bearer " + exchange_token(profile)}))
            return
        print(json.dumps(run_upload(profile, args), ensure_ascii=False))
    except DotError as error:
        print(f"Error: {error}", file=sys.stderr)
        raise SystemExit(1) from None
    except OSError:
        print("Error: Could not access the local Dot Assistant profile or input.", file=sys.stderr)
        raise SystemExit(1) from None
    except KeyboardInterrupt:
        print("Canceled.", file=sys.stderr)
        raise SystemExit(130) from None


if __name__ == "__main__":
    main()
