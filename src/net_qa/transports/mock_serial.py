"""Hardware-free simulated UART console transport for local demos and CI."""

from collections import deque

from net_qa.transports.base import BaseTransport
from net_qa.utils.exceptions import TransportError


class MockSerialTransport(BaseTransport):
    """Deterministic fake serial transport supporting fault-injection scenarios.

    Useful for learning transport layering and running CI without real hardware.
    """

    def __init__(
        self,
        *,
        responses: dict[str, str] | None = None,
        fail_connect_times: int = 0,
        boot_log: str = "",
        history_limit: int = 500,
    ) -> None:
        self._responses = responses or {
            "uname -a": "Linux mock-router 6.1.0 #1 SMP PREEMPT x86_64 GNU/Linux",
            "uptime": "01:23:45 up 1 day,  2:10,  load average: 0.12, 0.15, 0.11",
            "free -m": "Mem:  512  128  320  10  64  350",
        }
        self._fail_connect_remaining = fail_connect_times
        self._boot_log = boot_log
        self._connected = False
        self._history: deque[str] = deque(maxlen=history_limit)

    def connect(self) -> None:
        if self._fail_connect_remaining > 0:
            self._fail_connect_remaining -= 1
            raise TransportError("Simulated transient serial port error")
        self._connected = True
        if self._boot_log:
            for line in self._boot_log.splitlines():
                self._history.append(line)

    def close(self) -> None:
        self._connected = False

    def send_command(self, command: str, timeout_sec: float = 5.0) -> str:
        del timeout_sec
        if not self._connected:
            raise TransportError("Transport is not connected")
        self._history.append(f"> {command}")
        output = self._responses.get(command, f"mock-ok: {command}")
        for line in output.splitlines():
            self._history.append(line)
        return output

    def read_buffer_tail(self, lines: int = 200) -> str:
        if lines <= 0:
            return ""
        items = list(self._history)[-lines:]
        return "\n".join(items)
