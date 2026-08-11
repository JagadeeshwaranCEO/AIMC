# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - 2026-08-11

### Added
- Structured exception hierarchy (`runtime/exceptions.py`)
- Centralized logging configuration (`runtime/logging_config.py`)
- Environment-aware runtime config (`runtime/config.py`)
- JSON schema validation for device profiles (`runtime/schema.py`)
- Hardware optional dependency and mock serial tests
- Industry governance: LICENSE, CONTRIBUTING, SECURITY, CHANGELOG
- CI coverage reporting, pip-audit security scan, GitHub templates
- CLI entry points: `acr-demo`, `acr-test`
- Test suite: exceptions, config, schema contract, hardware mock,
  pulse-compiler improvements, core unit tests (126 pytest tests)

### Changed
- `ACRRuntime` accepts optional `ACRConfig` and uses structured errors
- CI enforces mypy on core runtime modules (no silent pass)
- `hardware/` packaged as optional install extra
- Exception hierarchy now inherits from `RuntimeError`
- mypy: `runtime/__init__.py` exports `__version__` (package metadata)
- ruff clean across runtime, tests, experiments, dashboard, hardware

### Fixed
- `ACRConfig.from_env` raised bare `ValueError` on malformed env — now `ACRConfigurationError`
- `ACRConfig.merge()` crashed on unknown keys — now routed to `extra`
- `DeviceManager.free_tile()` silently ignored unknown tile ids — now `ACRTileError`
- `live_demo.py` configure guard caught `ValueError` — now `ACRConfigurationError`

## [1.0.0] - 2026-07-26

### Added
- Unified `ACRRuntime` API combining emulator, HAL, drift compensation, and training
- Installable Python package with `pyproject.toml`
- 235 automated tests across 9 test files
- GitHub Actions CI (lint + test on Python 3.10–3.12)
- ESP32 hardware HAL backend and firmware scaffold
- Runtime specification v1.0 and academic whitepaper
