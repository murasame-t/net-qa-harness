"""Unit tests for serial/kernel log analyzer."""

from pathlib import Path

import pytest

from net_qa.tools.log_analyzer import analyze_log_file, analyze_log_text


@pytest.mark.unit
def test_normal_boot_log_is_healthy(sample_logs_dir: Path) -> None:
    report = analyze_log_file(sample_logs_dir / "normal_boot.log")
    assert report.is_healthy is True
    assert report.counts["boot_banner"] == 1
    assert report.counts["kernel_panic"] == 0
    assert report.counts["oom_killer"] == 0


@pytest.mark.unit
def test_crash_oom_log_flags_multiple_anomalies(sample_logs_dir: Path) -> None:
    report = analyze_log_file(sample_logs_dir / "crash_oom.log")
    assert report.is_healthy is False
    assert report.counts["kernel_panic"] == 1
    assert report.counts["oom_killer"] == 1
    assert report.counts["watchdog_reset"] == 1
    assert report.counts["wifi_disconnect"] == 1
    assert report.counts["boot_banner"] == 2
    assert report.to_dict()["finding_count"] == len(report.findings)


@pytest.mark.unit
def test_empty_and_null_padded_log_handled_safely() -> None:
    assert analyze_log_text("").is_healthy is True
    noisy = "\x00\x00Kernel panic - simulated\x00\n"
    report = analyze_log_text(noisy)
    assert report.is_healthy is False
    assert report.counts["kernel_panic"] == 1
