# Excerpt from the fixin simulator's private source, shown for illustration. Trimmed in places.
# © 2026 AM Solutions, LLC. All rights reserved; see LICENSE in the repository root.

def _u8(x: float) -> bytes:
    return bytes([max(0, min(255, round(x)))])


def _u16(x: float) -> bytes:
    v = max(0, min(0xFFFF, round(x)))
    return bytes([v >> 8, v & 0xFF])


def _pct(key: str) -> Callable[[Snapshot], bytes]:
    return lambda s: _u8(s[key] * 255 / 100)


def _temp(key: str) -> Callable[[Snapshot], bytes]:
    return lambda s: _u8(s[key] + 40)


def _trim(key: str) -> Callable[[Snapshot], bytes]:
    return lambda s: _u8(s[key] * 128 / 100 + 128)


def _narrowband(volt_key: str, trim_key: str | None) -> Callable[[Snapshot], bytes]:
    # A = volts * 200; B = short-term trim for this sensor, 0xFF = not used
    # for trim (downstream sensors).
    def enc(s: Snapshot) -> bytes:
        b = _trim(trim_key)(s) if trim_key else b"\xff"
        return _u8(s[volt_key] * 200) + b

    return enc


def _wideband(lambda_key: str) -> Callable[[Snapshot], bytes]:
    # AB = equivalence ratio * 32768; CD = (current mA + 128) * 256. Current
    # follows lambda: lean is positive, rich negative, ~0 mA at lambda 1.
    def enc(s: Snapshot) -> bytes:
        lam = s[lambda_key]
        current_ma = (lam - 1.0) * 1.6
        return _u16(lam * 32768) + _u16((current_ma + 128) * 256)

    return enc


def _cat(key: str) -> Callable[[Snapshot], bytes]:
    return lambda s: _u16((s[key] + 40) * 10)


def _boost(s: Snapshot) -> bytes:
    # PID 70: which parts follow (wanted A, measured A, how it's controlled),
    # then pressures in 1/32 kPa, turbo B's places empty, control = closed loop.
    return b"\x07" + _u16(s["boost_wanted_kpa"] * 32) + _u16(s["map_kpa"] * 32) + b"\x00" * 4 + b"\x02"


# ...

def supported_bitmap(pids: set[int], block: int) -> bytes:
    """The 4-byte answer to PID `block` (00, 20, 40, ...): bit 31 is PID
    block+1, bit 0 is PID block+32, which doubles as "ask the next block"."""
    mask = 0
    for pid in pids:
        if block < pid <= block + 0x20:
            mask |= 1 << (32 - (pid - block))
    return mask.to_bytes(4, "big")


def bitmap_pids(supported: set[int]) -> set[int]:
    """Which bitmap PIDs (00, 20, ...) an ECU must answer so a scanner can
    walk to every PID in `supported`: 00 always, then each block that still
    has something after it."""
    out = {0x00}
    highest = max(supported, default=0)
    block = 0x20
    while block < highest and block <= 0xC0:
        out.add(block)
        block += 0x20
    return out
