"""Custom exception hierarchy for clear failure classification."""


class NetQAError(Exception):
    """Base exception for all harness errors."""


class TransportError(NetQAError):
    """Raised when connecting to or communicating with a target fails."""


class CommandTimeoutError(TransportError):
    """Raised when a device command does not return within the deadline."""


class PingTimeoutError(TransportError):
    """Raised when a ping check fails or times out."""


class ParseError(NetQAError):
    """Raised when command output or metric payloads cannot be parsed."""


class BaselineAssertionError(NetQAError):
    """Raised when measured performance metrics violate baseline thresholds."""
