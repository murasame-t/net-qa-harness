"""Unit tests for retry_with_backoff."""

import pytest

from net_qa.utils.exceptions import TransportError
from net_qa.utils.retry import retry_with_backoff


@pytest.mark.unit
def test_retry_succeeds_after_transient_failures() -> None:
    calls = {"count": 0}
    recorded_delays: list[float] = []

    @retry_with_backoff(
        max_attempts=3,
        base_delay_sec=0.5,
        backoff_factor=2.0,
        exceptions=(TransportError,),
        sleeper=recorded_delays.append,
    )
    def flaky_connect() -> str:
        calls["count"] += 1
        if calls["count"] < 3:
            raise TransportError("temporary drop")
        return "connected"

    assert flaky_connect() == "connected"
    assert calls["count"] == 3
    assert recorded_delays == [0.5, 1.0]


@pytest.mark.unit
def test_retry_raises_after_exhausting_attempts() -> None:
    recorded_delays: list[float] = []

    @retry_with_backoff(
        max_attempts=2,
        base_delay_sec=0.1,
        exceptions=(TransportError,),
        sleeper=recorded_delays.append,
    )
    def always_fail() -> None:
        raise TransportError("still down")

    with pytest.raises(TransportError, match="still down"):
        always_fail()
    assert recorded_delays == [0.1]
