# Changelog

All notable changes to `net-qa-harness` will be documented in this file.

## [0.1.0] - 2027-01-04
### Added
- Layered package layout (`transports/`, `tools/`, `utils/`) with `pyproject.toml`.
- `BaseTransport` abstraction and `MockSerialTransport` for hardware-free runs.
- `LogAnalyzer` detecting kernel panic, OOM killer, reboot loops, and Wi-Fi drops.
- `parse_iperf3_json` and baseline threshold assertion helper.
- Exponential backoff retry decorator with injectable sleeper for deterministic unit tests.
- `pytest` failure hook capturing recent console output under `artifacts/`.
- `Dockerfile`, `.pre-commit-config.yaml`, and GitHub Actions CI (`ruff`, `mypy`, `pytest`).
