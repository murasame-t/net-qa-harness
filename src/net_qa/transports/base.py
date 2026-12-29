"""Simple base transport class decoupling tests from serial/SSH implementations.

Written as a plain Python class (no ABC/metaclass) so beginners can read and
extend it using basic OOP inheritance.
"""

from types import TracebackType


class BaseTransport:
    """Minimal synchronous console transport interface for networking targets."""

    def connect(self) -> None:
        """Open the connection to the target device."""
        raise NotImplementedError("Subclasses must implement connect()")

    def close(self) -> None:
        """Close the connection and release resources."""
        raise NotImplementedError("Subclasses must implement close()")

    def send_command(self, command: str, timeout_sec: float = 5.0) -> str:
        """Execute a command and return its raw console output."""
        raise NotImplementedError("Subclasses must implement send_command()")

    def read_buffer_tail(self, lines: int = 200) -> str:
        """Return the last N lines recorded on this console for failure triage."""
        raise NotImplementedError("Subclasses must implement read_buffer_tail()")

    def __enter__(self) -> "BaseTransport":
        self.connect()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self.close()
