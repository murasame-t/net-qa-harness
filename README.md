# net-qa-harness

A layered, hardware-optional Python test automation harness designed for networking devices (routers, gateways, Wi-Fi SoCs, and OpenWrt-based targets).

> **Note**: Every log, metric, and device fixture inside this repository is **100% synthetic** and safe for public CI and portfolio review. No proprietary firmware, hardware samples, or internal scripts are used.

## Architecture

```mermaid
flowchart TD
    T["tests/ (pytest fixtures, parametrized suites, failure hooks)"] --> TR["transports/ (BaseTransport, MockSerialTransport, Pty/PySerial)"]
    T --> TL["tools/ (LogAnalyzer, iperf3 JSON parser & baseline checker)"]
    TR --> U["utils/ (exceptions, structured logging, backoff retry)"]
    TL --> U
    T --> ART["artifacts/ (auto-captured console tail & JSON summary on failure)"]
```

## Key Engineering Highlights

1. **Transport decoupling**: Test cases depend on `BaseTransport`, never on a specific COM port or SSH library. Swap `MockSerialTransport` for virtual `pty`/OpenWrt QEMU or real hardware without rewriting test assertions.
2. **Failure triage hook**: `tests/conftest.py` captures the latest console buffer whenever a test fails and writes it under `artifacts/` for fast debugging and CI artifact upload.
3. **Hardware-free CI**: Core `ping` monitor, log parser, retry decorator, and mock smoke tests run cleanly on GitHub Actions on every Pull Request, guarded by `ruff` and `pytest`. *(Strict `mypy` is intentionally deferred until you are comfortable with core Python.)*
4. **Config separation**: Credentials and real port definitions stay out of Git (see `configs/devices.example.yaml` and `.gitignore`).

## Quick Start

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate

pip install -e ".[dev]"

ruff check src tests
pytest -v
```

### Run inside Docker

```bash
docker build -t net-qa-harness:dev .
docker run --rm net-qa-harness:dev
```

## Git Workflow Convention (Solo Practice)

- Never commit directly to `main`; create `feat/<topic>` or `fix/<topic>` branches.
- Follow Conventional Commits (e.g., `feat(tools): detect watchdog reset patterns`).
- Open a Pull Request and wait for CI checks to pass before merging.
- Tag milestones (`git tag v0.1.0`) and record updates in `CHANGELOG.md`.

## Roadmap

- [x] `v0.1.0` — Layered skeleton, retry utility, mock serial transport, log analyzer, `iperf3` parser, failure hook, Docker & CI.
- [ ] `v0.2.0` — `SshTransport` (`paramiko`) + optional OpenWrt QEMU integration test.
- [ ] `v0.3.0` — Allure attachments, CLI entry point, and `scapy` protocol sanity helpers.
- [ ] Companion service: `lab-hub` (FastAPI testbed pool & AI-assisted log triage).
