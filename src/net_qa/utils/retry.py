"""Exponential backoff retry utility with injectable sleep for fast unit tests."""

import time
from collections.abc import Callable
from functools import wraps
from typing import ParamSpec, TypeVar

from net_qa.utils.logging import get_logger

P = ParamSpec("P")
T = TypeVar("T")

logger = get_logger(__name__)


def retry_with_backoff(
    *,
    max_attempts: int = 3,
    base_delay_sec: float = 0.2,
    backoff_factor: float = 2.0,
    exceptions: tuple[type[BaseException], ...] = (Exception,),
    sleeper: Callable[[float], None] = time.sleep,
) -> Callable[[Callable[P, T]], Callable[P, T]]:
    """Retry a callable on transient exceptions using exponential backoff."""
    if max_attempts < 1:
        raise ValueError("max_attempts must be >= 1")
    if base_delay_sec < 0:
        raise ValueError("base_delay_sec must be >= 0")

    def decorator(func: Callable[P, T]) -> Callable[P, T]:
        @wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> T:
            delay = base_delay_sec
            last_error: BaseException | None = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as exc:
                    last_error = exc
                    if attempt == max_attempts:
                        break
                    logger.warning(
                        "Attempt %d/%d for %s failed (%s); retrying in %.2fs",
                        attempt,
                        max_attempts,
                        func.__name__,
                        exc,
                        delay,
                    )
                    sleeper(delay)
                    delay *= backoff_factor
            assert last_error is not None
            raise last_error

        return wrapper

    return decorator
