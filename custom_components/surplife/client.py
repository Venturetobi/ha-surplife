"""Persistent TCP transport and shared RGBW cache for SurpLife."""
from __future__ import annotations

import socket
import threading
import time

from .protocol import state_query, parse_state, channel_command


class SurpLifeError(Exception):
    """Communication or protocol error."""


class SurpLifeClient:
    def __init__(self, host: str, port: int = 5577, timeout: float = 5.0):
        self.host, self.port, self.timeout = host, port, timeout
        self._sock = None
        self._lock = threading.RLock()
        self._channels = [0, 0, 0, 0]
        self._is_on = False

    def close(self):
        with self._lock:
            if self._sock:
                try:
                    self._sock.close()
                finally:
                    self._sock = None

    def _connect(self):
        if self._sock is None:
            s = socket.create_connection((self.host, self.port), timeout=self.timeout)
            s.settimeout(0.35)
            self._sock = s
        return self._sock

    def _exchange(self, payload: bytes, wait: float = 1.2) -> bytes:
        with self._lock:
            s = self._connect()
            try:
                s.sendall(payload)
                deadline = time.monotonic() + wait
                chunks = []
                while time.monotonic() < deadline:
                    try:
                        part = s.recv(2048)
                        if not part:
                            raise OSError("Controller closed the TCP connection")
                        chunks.append(part)
                        # A status frame is 28 bytes; keep reading until timeout
                        # so split TCP segments are joined.
                    except socket.timeout:
                        if chunks:
                            break
                return b"".join(chunks)
            except OSError:
                self.close()
                raise

    def get_channel(self, index: int) -> int:
        with self._lock:
            return int(self._channels[index])

    def set_channel(self, index: int, value: int):
        value = max(0, min(255, int(value)))
        with self._lock:
            updated = list(self._channels)
            updated[index] = value
            self._exchange(channel_command(*updated), wait=0.5)
            self._channels = updated

    def get_state(self):
        raw = self._exchange(state_query(), wait=1.0)
        try:
            state = parse_state(raw)
        except ValueError as err:
            raise SurpLifeError(
                f"Keine lesbare Statusantwort von {self.host}:{self.port}: "
                f"{raw.hex() or 'leer'}"
            ) from err
        with self._lock:
            self._is_on = bool(state["is_on"])
            # If the controller reports all channels as zero while off,
            # retain the last commanded nonzero values for the next ON action.
            channels = list(state["channels"])
            if any(channels):
                self._channels = channels
        return state

    def is_on(self) -> bool:
        with self._lock:
            return self._is_on

    def set_power(self, turn_on: bool):
        with self._lock:
            if turn_on:
                values = list(self._channels)
                if not any(values):
                    # Restore a visible default only if no prior color is known.
                    values = [255, 255, 255, 0]
                self._exchange(channel_command(*values), wait=0.5)
                self._channels = values
                self._is_on = True
            else:
                self._exchange(channel_command(0, 0, 0, 0), wait=0.5)
                self._is_on = False
