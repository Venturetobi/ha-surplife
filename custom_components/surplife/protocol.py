"""SurpLife ZG-BK38 LAN protocol helpers.

The outer response frame and RGBW byte positions are derived from the
provided FRITZ!Box capture. Response payload:
EA 81 01 00 82 01 <power> 00 04 <red> <green> <blue> <white> ...
"""
_counter = 0
FRAME_MARKER = bytes.fromhex("B0 B1 B2 B3")


def _wrap(inner: bytes) -> bytes:
    global _counter
    header = FRAME_MARKER + bytes((0x00, 0x01, 0x02, _counter & 0xFF, 0x00, len(inner)))
    body = header + inner
    checksum = sum(body) & 0xFF
    _counter = (_counter + 1) & 0xFF
    return body + bytes((checksum,))


def channel_command(red: int, green: int, blue: int, white: int) -> bytes:
    values = [max(0, min(255, int(v))) for v in (red, green, blue, white)]
    return _wrap(bytes((0xEB, 0x01, 0x00, 0x04, *values)))


def state_query() -> bytes:
    return _wrap(bytes.fromhex("EA 81 8A 8B"))


def parse_state(stream: bytes) -> dict:
    """Find and decode a checksum-valid 28-byte status response."""
    start = 0
    while True:
        pos = stream.find(FRAME_MARKER, start)
        if pos < 0:
            break
        if len(stream) - pos < 11:
            break
        payload_len = stream[pos + 9]
        frame_len = 10 + payload_len + 1
        if len(stream) - pos >= frame_len:
            frame = stream[pos:pos + frame_len]
            payload = frame[10:-1]
            checksum_ok = (sum(frame[:-1]) & 0xFF) == frame[-1]
            if (checksum_ok and len(payload) >= 13
                    and payload[:6] == bytes.fromhex("EA 81 01 00 82 01")
                    and payload[6] in (0x23, 0x24)
                    and payload[8] == 0x04):
                return {
                    "is_on": payload[6] == 0x23,
                    "power_code": payload[6],
                    "channels": tuple(payload[9:13]),
                    "red": payload[9],
                    "green": payload[10],
                    "blue": payload[11],
                    "white": payload[12],
                    "raw": frame.hex(),
                }
        start = pos + 1
    raise ValueError(f"No recognized SurpLife status frame: {stream.hex()}")
