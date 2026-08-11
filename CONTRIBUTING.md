# Contributing to ACR Runtime

Thank you for your interest in contributing. This project targets research and
industrial adoption of analog in-memory compute runtimes.

## Development Setup

```bash
git clone https://github.com/JagadeeshwaranCEO/AIMC.git
cd AIMC
pip install -e ".[dev]"
pre-commit install
```

Optional extras:

```bash
pip install -e ".[torch]"       # PyTorch training bridge
pip install -e ".[dashboard]"   # Streamlit monitoring UI
pip install -e ".[hardware]"    # ESP32 serial backend
```

## Running Checks

```bash
make lint          # ruff
make typecheck     # mypy (core modules)
make test          # full suite
make test-quick    # numpy-only, no torch
make test-cov      # with coverage report
```

## Code Standards

- **Python 3.10+** with type hints on all new public APIs
- **Package imports**: use `from runtime.module import X`, never bare imports
- **Exceptions**: raise from `runtime.exceptions` hierarchy, not bare `ValueError`
- **Logging**: use `get_logger(__name__)` from `runtime.logging_config`
- **Tests**: add pytest tests in `tests/test_*.py`; keep deterministic seeds
- **Formatting**: `make format` before committing (ruff)

## Pull Request Process

1. Fork and create a feature branch (`cursor/short-description` or `feat/name`)
2. Ensure `make lint test` passes locally
3. Update `CHANGELOG.md` under `[Unreleased]` for user-visible changes
4. Open a PR with a clear summary and test plan

## Reporting Issues

Use GitHub Issues with:

- Python version and OS
- Minimal reproduction steps
- Expected vs actual behavior

For security vulnerabilities, see [SECURITY.md](SECURITY.md).

## Architecture Notes

See [AGENTS.md](AGENTS.md) for module boundaries, dual-class gotchas, and test conventions.
