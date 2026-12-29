"""Hardware-free end-to-end smoke tests using MockSerialTransport."""

from pathlib import Path

import pytest

from net_qa.tools.iperf_parser import assert_throughput_baseline, parse_iperf3_json
from net_qa.tools.log_analyzer import analyze_log_text
from net_qa.transports.mock_serial import MockSerialTransport
from net_qa.utils.exceptions import TransportError
from net_qa.utils.retry import retry_with_backoff


@pytest.mark.functional
def test_mock_router_boot_and_commands(mock_transport: MockSerialTransport) -> None:
    uname = mock_transport.send_command("uname -a")
    assert "mock-router" in uname

    report = analyze_log_text(mock_transport.read_buffer_tail(lines=50))
    assert report.is_healthy is True


@pytest.mark.functional
def test_mock_transport_reconnects_after_transient_drop() -> None:
    transport = MockSerialTransport(fail_connect_times=2)
    delays: list[float] = []

    connect_fn = retry_with_backoff(
        max_attempts=3,
        base_delay_sec=0.05,
        exceptions=(TransportError,),
        sleeper=delays.append,
    )(transport.connect)

    connect_fn()
    assert delays == [0.05, 0.1]
    assert "up 1 day" in transport.send_command("uptime")
    transport.close()


@pytest.mark.functional
def test_iperf_baseline_smoke(sample_logs_dir: Path) -> None:
    raw = (sample_logs_dir / "iperf_sample.json").read_text(encoding="utf-8")
    metrics = parse_iperf3_json(raw)
    assert_throughput_baseline(metrics, min_mbps=450.0, max_retransmits=20)
