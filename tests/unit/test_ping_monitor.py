"""Unit tests for PingTarget and concurrent ping checks."""

import subprocess

import pytest

from net_qa.tools.ping_monitor import PingTarget, check_targets_concurrently
from net_qa.utils.exceptions import PingTimeoutError


def _fake_runner(host: str, count: int, timeout_sec: float) -> subprocess.CompletedProcess[str]:
    del timeout_sec
    if host == "127.0.0.1":
        return subprocess.CompletedProcess(
            args=["ping", "-c", str(count), host],
            returncode=0,
            stdout="2 packets transmitted, 2 received, 0% packet loss",
            stderr="",
        )
    if host == "192.0.2.99":
        raise PingTimeoutError("simulated timeout")
    return subprocess.CompletedProcess(
        args=["ping", "-c", str(count), host],
        returncode=1,
        stdout="Destination Host Unreachable",
        stderr="",
    )


@pytest.mark.unit
def test_single_ping_target_ok_and_fail() -> None:
    ok_res = PingTarget("local", "127.0.0.1").check(runner=_fake_runner)
    fail_res = PingTarget("unreachable", "192.0.2.1").check(runner=_fake_runner)

    assert ok_res.ok is True
    assert "0% packet loss" in ok_res.excerpt
    assert fail_res.ok is False
    assert fail_res.returncode == 1


@pytest.mark.unit
def test_concurrent_ping_handles_timeouts_and_keeps_order() -> None:
    targets = [
        PingTarget("A-ok", "127.0.0.1"),
        PingTarget("B-timeout", "192.0.2.99"),
        PingTarget("C-fail", "192.0.2.1"),
    ]
    results = check_targets_concurrently(targets, runner=_fake_runner)

    assert [r.name for r in results] == ["A-ok", "B-timeout", "C-fail"]
    assert [r.ok for r in results] == [True, False, False]
    assert "simulated timeout" in results[1].excerpt
