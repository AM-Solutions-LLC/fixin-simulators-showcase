# Excerpt from the fixin simulator's private source, shown for illustration. Trimmed in places.
# © 2026 AM Solutions, LLC. All rights reserved; see LICENSE in the repository root.

"""Diagnostic trouble codes: the text a person reads (P0301) and the two
bytes SAE J1979 puts on the wire (03 01).

The first two bits of the high byte are the system letter (P, C, B, U), the
next two the first digit (0-3), and the remaining twelve bits the last three
hex digits. UDS adds a third "failure type" byte after the same two bytes.

"""

from __future__ import annotations

import re

LETTERS = "PCBU"
_PATTERN = re.compile(r"^[PCBU][0-3][0-9A-F]{3}$")


def normalize(code: str) -> str:
    """Upper-case and validate a code like 'p0301'. Raises ValueError."""
    c = code.strip().upper()
    if not _PATTERN.match(c):
        raise ValueError(f"not a trouble code: {code!r} (expected like P0301)")
    return c


def to_bytes(code: str) -> bytes:
    c = normalize(code)
    rest = int(c[2:], 16)
    hi = (LETTERS.index(c[0]) << 6) | (int(c[1]) << 4) | (rest >> 8)
    return bytes([hi, rest & 0xFF])


def from_bytes(hi: int, lo: int) -> str:
    return f"{LETTERS[hi >> 6]}{(hi >> 4) & 0x3}{hi & 0xF:X}{lo:02X}"
