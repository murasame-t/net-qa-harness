"""Parse iperf3 JSON output and enforce throughput/retransmit baselines."""

import json
from dataclasses import dataclass

from net_qa.utils.exceptions import BaselineAssertionError, ParseError


@dataclass(frozen=True)
class IperfMetrics:
    """Normalized summary extracted from an ``iperf3 --json`` payload."""

    sent_mbps: float
    received_mbps: float
    retransmits: int
    duration_sec: float


def parse_iperf3_json(raw_payload: str) -> IperfMetrics:
    """Parse ``iperf3 -J`` stdout into structured :class:`IperfMetrics`."""
    try:
        data = json.loads(raw_payload)
    except json.JSONDecodeError as exc:
        raise ParseError(f"Invalid iperf3 JSON payload: {exc}") from exc

    if not isinstance(data, dict) or "end" not in data:
        raise ParseError("Missing required 'end' section in iperf3 JSON")

    end = data["end"]
    if not isinstance(end, dict):
        raise ParseError("Malformed 'end' section in iperf3 JSON")

    try:
        sum_sent = end["sum_sent"]
        sum_received = end["sum_received"]
        sent_bps = float(sum_sent["bits_per_second"])
        recv_bps = float(sum_received["bits_per_second"])
        retransmits = int(sum_sent.get("retransmits", 0))
        duration_sec = float(sum_sent["seconds"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ParseError(f"Incomplete iperf3 summary fields: {exc}") from exc

    return IperfMetrics(
        sent_mbps=round(sent_bps / 1_000_000, 2),
        received_mbps=round(recv_bps / 1_000_000, 2),
        retransmits=retransmits,
        duration_sec=round(duration_sec, 2),
    )


def assert_throughput_baseline(
    metrics: IperfMetrics,
    *,
    min_mbps: float,
    max_retransmits: int,
) -> None:
    """Raise :class:`BaselineAssertionError` when metrics miss configured thresholds."""
    failures: list[str] = []
    if metrics.received_mbps < min_mbps:
        failures.append(f"received_mbps={metrics.received_mbps} < min_mbps={min_mbps}")
    if metrics.retransmits > max_retransmits:
        failures.append(
            f"retransmits={metrics.retransmits} > max_retransmits={max_retransmits}"
        )
    if failures:
        raise BaselineAssertionError("Baseline check failed: " + "; ".join(failures))
