"""Shared pytest fixtures and automatic failure-artifact capture hook."""

import json
import re
from collections.abc import Generator
from pathlib import Path

import pytest

from net_qa.transports.mock_serial import MockSerialTransport

REPO_ROOT = Path(__file__).resolve().parent.parent
SAMPLE_LOGS_DIR = REPO_ROOT / "data" / "sample_logs"
ARTIFACTS_DIR = REPO_ROOT / "artifacts"


@pytest.fixture
def sample_logs_dir() -> Path:
    """Return path to 100% synthetic sample logs."""
    return SAMPLE_LOGS_DIR


@pytest.fixture
def mock_transport() -> Generator[MockSerialTransport, None, None]:
    """Provide a connected synthetic serial console and guarantee cleanup."""
    boot_log = (SAMPLE_LOGS_DIR / "normal_boot.log").read_text(encoding="utf-8")
    transport = MockSerialTransport(boot_log=boot_log)
    with transport:
        yield transport


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(
    item: pytest.Item,
    call: pytest.CallInfo[None],
) -> Generator[None, object, None]:
    """Capture recent transport console tail into artifacts/ when a test fails."""
    del call
    outcome = yield
    report = outcome.get_result()  # type: ignore[attr-defined]
    if report.when == "call" and report.failed:
        transport = item.funcargs.get("mock_transport")
        if transport is None:
            return
        ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
        safe_name = re.sub(r"[^a-zA-Z0-9_.-]+", "_", item.nodeid)
        console_path = ARTIFACTS_DIR / f"{safe_name}.console.log"
        meta_path = ARTIFACTS_DIR / f"{safe_name}.meta.json"
        console_path.write_text(transport.read_buffer_tail(lines=200), encoding="utf-8")
        meta_path.write_text(
            json.dumps({"nodeid": item.nodeid, "outcome": report.outcome}, indent=2),
            encoding="utf-8",
        )
