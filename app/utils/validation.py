"""Validation helpers for user supplied strings."""

import re

_IDENTIFIER_PATTERN = re.compile(r"^[A-Za-z0-9_ \-]+$")


def validate_identifier(value: str) -> str:
    """Validate metadata identifiers to guard against DMV injection."""

    if not value:
        raise ValueError("Identifier cannot be empty")
    if not _IDENTIFIER_PATTERN.match(value):
        raise ValueError("Identifier contains unsupported characters")
    return value
