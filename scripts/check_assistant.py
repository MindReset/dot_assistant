#!/usr/bin/env python3
"""Check the Dot Assistant local helpers without real credentials or uploads."""

import argparse
import asyncio
import base64
import contextlib
import hashlib
import io
import json
import os
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from urllib.parse import parse_qs

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dot_assistant import DotError, assistant, assistant_upload


ID = "a" * 24
SIGNED_URL = "https://os.mindreset.tech/staging?q-signature=private"
LEGACY_SIGNED_URL = "https://dot-123.cos.ap-guangzhou.myqcloud.com/staging?q-signature=private"
TARGET = {"url": SIGNED_URL, "headers": {"x-cos-acl": "private"}}


class AssistantChecks(unittest.TestCase):
    def test_configure_persists_private_named_profile_without_overwrite(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(Path, "home", return_value=Path(directory)):
            with patch.object(assistant.getpass, "getpass", side_effect=["client", "secret"]):
                with contextlib.redirect_stdout(io.StringIO()) as stdout:
                    assistant.configure("team-canary", "organization", canary=True)
            self.assertNotIn("secret", stdout.getvalue())
            profile = assistant.read_profile("team-canary")
            self.assertEqual(profile.resource, assistant.CANARY_URL + assistant.MCP_PATH)
            path = assistant.profile_path("team-canary")
            self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
            with self.assertRaisesRegex(DotError, "already exists"):
                assistant.configure("team-canary", "personal", canary=False)
            path.chmod(0o644)
            with self.assertRaisesRegex(DotError, "private file"):
                assistant.read_profile("team-canary")

    def test_exchange_sends_account_scopes_and_only_trusted_resource(self):
        for account in assistant.SCOPES:
            with self.subTest(account=account):
                profile = assistant.Profile(account, "client", "secret")
                scopes = " ".join(assistant.SCOPES[account])
                result = json.dumps({"access_token": "abc.def", "token_type": "Bearer", "scope": scopes}).encode()
                with patch.object(assistant.urllib.request, "build_opener") as build_opener:
                    opener = build_opener.return_value
                    opener.open.return_value = io.BytesIO(result)
                    self.assertEqual(assistant.exchange_token(profile), "abc.def")
                request = opener.open.call_args.args[0]
                self.assertEqual(request.full_url, assistant.BASE_URL + "/api/authV2/oauth2/token")
                self.assertEqual(request.get_header("Authorization"), "Basic " + base64.b64encode(b"client:secret").decode())
                self.assertEqual(parse_qs(request.data.decode()), {
                    "grant_type": ["client_credentials"], "resource": [profile.resource], "scope": [scopes],
                })
                self.assertIsInstance(build_opener.call_args.args[0], assistant.NoRedirect)

    def test_put_sends_exact_bytes_and_only_required_headers(self):
        response = io.BytesIO()
        response.status = 200
        with patch.object(assistant_upload.urllib.request, "build_opener") as build_opener:
            build_opener.return_value.open.return_value = response
            assistant_upload.put_artifact(TARGET, b"firmware")
            request = build_opener.return_value.open.call_args.args[0]
            self.assertEqual(request.full_url, SIGNED_URL)
            self.assertEqual(request.get_method(), "PUT")
            self.assertEqual(request.data, b"firmware")
            self.assertEqual({k.lower(): v for k, v in request.header_items()}, {
                "x-cos-acl": "private", "content-length": "8",
            })
            for target in (
                {**TARGET, "url": SIGNED_URL.replace("os.mindreset.tech", "os.mindreset.tech.example.org")},
                {**TARGET, "url": SIGNED_URL.replace("os.mindreset.tech", "cdn.mindreset.tech")},
                {**TARGET, "url": LEGACY_SIGNED_URL.replace("myqcloud.com", "myqcloud.com.example.org")},
                {**TARGET, "headers": {"Authorization": "malicious"}},
            ):
                with self.assertRaisesRegex(DotError, "invalid signed upload target"):
                    assistant_upload.put_artifact(target, b"firmware")
            self.assertEqual(build_opener.return_value.open.call_count, 1)
            assistant_upload.put_artifact({**TARGET, "url": LEGACY_SIGNED_URL}, b"firmware")
            self.assertEqual(build_opener.return_value.open.call_args.args[0].full_url, LEGACY_SIGNED_URL)

    def test_upload_reuses_read_bytes_and_sanitizes_receipt(self):
        with tempfile.TemporaryDirectory() as directory:
            previous = Path.cwd()
            os.chdir(directory)
            try:
                file = Path("version.bin")
                file.write_bytes(b"confirmed bytes")
                updater = Path("updater.bin")
                updater.write_bytes(b"updater")
                args = argparse.Namespace(
                    firmware_id=ID, version="1.2.3-beta.1", channel="TESTING", archive=None, merged=None, ota=file, updater=updater,
                    revision_version_id=None, review_id=None, retain_file=[], release_notes=None,
                )
                body, files = assistant_upload.build_upload(args)
                file.write_bytes(b"changed")
                self.assertEqual(body["artifacts"]["ota"], {
                    "name": "version.bin", "size": 15, "sha256": hashlib.sha256(b"confirmed bytes").hexdigest(),
                })
                self.assertEqual(body["artifacts"]["updater"]["sha256"], hashlib.sha256(b"updater").hexdigest())
                args.ota = None
                with self.assertRaisesRegex(DotError, "Upload or retain"):
                    assistant_upload.build_upload(args)
                args.ota = file
                file.unlink()
                file.symlink_to("/etc/passwd")
                with self.assertRaisesRegex(DotError, "inside the current project"):
                    assistant_upload.build_upload(args)
            finally:
                os.chdir(previous)

        operations = []
        updater_target = {**TARGET, "url": SIGNED_URL.replace("/staging?", "/updater?")}

        async def call(tool, arguments):
            operations.append((tool, arguments))
            if tool == "dot_org_prepare_upload":
                return {"uploadId": ID, "uploads": {"ota": TARGET, "updater": updater_target}}
            return {"id": ID, "version": "1.2.3-beta.1", "state": "draft", "downloads": [SIGNED_URL]}

        with patch.object(assistant_upload, "put_artifact") as put, contextlib.redirect_stderr(io.StringIO()):
            receipt = asyncio.run(assistant_upload.upload_files(call, body, files))
            self.assertEqual([call.args for call in put.call_args_list], [(TARGET, b"confirmed bytes"), (updater_target, b"updater")])
            self.assertEqual(receipt, {"uploadId": ID, "id": ID, "version": "1.2.3-beta.1", "state": "draft"})
            operations.clear()
            put.side_effect = DotError("Upload failed.")
            with self.assertRaisesRegex(DotError, ID) as error:
                asyncio.run(assistant_upload.upload_files(call, body, files))
            self.assertNotIn(SIGNED_URL, str(error.exception))
            self.assertEqual(operations, [("dot_org_prepare_upload", body)])

        async def fail_completion(tool, arguments):
            self.assertEqual((tool, arguments), ("dot_org_complete_upload", {"uploadId": ID}))
            raise DotError("Connection interrupted.")

        with self.assertRaisesRegex(DotError, "Use --upload-id") as error:
            asyncio.run(assistant_upload.complete_upload(fail_completion, ID))
        self.assertIn(ID, str(error.exception))

    def test_mcp_text_results_allow_only_safe_error_codes(self):
        result = SimpleNamespace(
            structured_content=None,
            content=[SimpleNamespace(text=json.dumps({"url": SIGNED_URL}))],
            is_error=False,
        )
        self.assertEqual(assistant_upload.tool_object(result, "prepare"), {"url": SIGNED_URL})
        result.is_error = True
        with self.assertRaisesRegex(DotError, r"^Dot rejected prepare\.$"):
            assistant_upload.tool_object(result, "prepare")


if __name__ == "__main__":
    unittest.main()
