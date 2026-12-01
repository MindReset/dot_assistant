"""Credential and upload helpers for Dot Assistant."""

BASE_URL = "https://dot.mindreset.tech"
DEFAULT_TIMEOUT_SECONDS = 30


class DotError(Exception):
    """A safe error to display when a Dot Assistant command cannot complete."""
