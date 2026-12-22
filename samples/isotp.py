# Excerpt from the fixin simulator's private source, shown for illustration. Trimmed in places.
# © 2026 AM Solutions, LLC. All rights reserved; see LICENSE in the repository root.

"""ISO 15765-2 (ISO-TP): how an answer longer than one 8-byte CAN frame is
cut into frames, and how an ELM327 prints those frames.

Single frame:      0L dd dd dd dd dd dd dd       (L = length, up to 7)
First frame:       1L LL dd dd dd dd dd dd       (12-bit length, 6 data bytes)
Consecutive frame: 2N dd dd dd dd dd dd dd       (N = sequence 1..F, 0, 1...)
Flow control:      30 BS ST                       (tester: "go on")

Frames are padded to 8 bytes with the ECU's fill byte (OBD on CAN always
sends 8-byte frames). The CAN responder and the ELM327 front-end both cut
answers here, so the reader prints exactly the frames the bus would carry.
"""

from __future__ import annotations


def segment(payload: bytes, padding: int | None = 0x00, ext: int | None = None) -> list[bytes]:
    if not payload:
        raise ValueError("empty ISO-TP payload")
    if len(payload) > 0xFFF:
        raise ValueError("ISO-TP payload over 4095 bytes")

    def pad(frame: bytes) -> bytes:
        return frame if padding is None else frame.ljust(8, bytes([padding]))

    pre = b"" if ext is None else bytes([ext])
    room = 7 - len(pre)
    if len(payload) <= room:
        return [pad(pre + bytes([len(payload)]) + payload)]
    n = len(payload)
    frames = [pre + bytes([0x10 | (n >> 8), n & 0xFF]) + payload[: room - 1]]
    rest, seq = payload[room - 1 :], 1
    while rest:
        frames.append(pad(pre + bytes([0x20 | (seq & 0xF)]) + rest[:room]))
        rest, seq = rest[room:], seq + 1
    return frames


def frame_type(frame: bytes) -> int:
    return frame[0] >> 4 if frame else -1


class Reassembler:
    """Collects one multi-frame message. feed() returns the payload when it
    is complete, None while more is expected; raises ValueError on a frame
    out of sequence."""

    def __init__(self, first: bytes):
        if frame_type(first) != 1:
            raise ValueError("not a first frame")
        self.length = ((first[0] & 0x0F) << 8) | first[1]
        self.data = bytearray(first[2:8])
        self.next_seq = 1

    def feed(self, frame: bytes) -> bytes | None:
        if frame_type(frame) != 2 or frame[0] & 0x0F != self.next_seq & 0x0F:
            raise ValueError("consecutive frame out of sequence")
        self.next_seq += 1
        self.data += frame[1:8]
        if len(self.data) >= self.length:
            return bytes(self.data[: self.length])
        return None


def decode_single(frame: bytes) -> bytes | None:
    """Payload of a single frame, None if it isn't one."""
    if frame_type(frame) != 0:
        return None
    n = frame[0] & 0x0F
    if not 1 <= n <= 7 or len(frame) < n + 1:
        return None
    return bytes(frame[1 : 1 + n])
