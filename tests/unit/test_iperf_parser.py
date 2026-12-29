"""Unit tests for iperf3 JSON parsing and baseline assertions."""

from pathlib import Path

import pytest

from net_qa.tools.iperf_parser import assert_throughput_baseline, parse_iperf3_json
from net_qa.utils.exceptions import BaselineAssertionError, ParseError


@pytest.mark.unit
def test_parse_valid_iperf3_json_and_pass_baseline(sample_logs_dir: Path) -> None:
    raw = (sample_logs_dir / "iperf_sample.json").read_text(encoding="utf-8")
    metrics = parse_iperf3_json(raw)
    assert metrics.sent_mbps == 544.0
    assert metrics.received_mbps == 538.0
    assert metrics.retransmits == 4
    assert metrics.duration_sec == 10.0

    assert_throughput_baseline(metrics, min_mbps=450.0, max_retransmits=20)


@pytest.mark.unit
def test_baseline_violation_raises_clear_error(sample_logs_dir: Path) -> None:
    raw = (sample_logs_dir / "iperf_sample.json").read_text(encoding="utf-8")
    metrics = parse_iperf3_json(raw)

    with pytest.raises(BaselineAssertionError, match="received_mbps"):
        assert_throughput_baseline(metrics, min_mbps=600.0, max_retransmits=2)


@pytest.mark.unit
@pytest.mark.parametrize("bad_payload", ["{truncated", "{}", '{"end": {}}'])
def test_invalid_payloads_raise_parse_error(bad_payload: str) -> None:
    with pytest.raises(ParseError):
        parse_iperf3_json(bad_payload)
