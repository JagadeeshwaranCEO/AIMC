# ACR (Analog Compute Runtime) - Agent Instructions

## Quick Start

```bash
# Install the package (editable, for development)
pip install -e .

# Or install core deps without package installation:
pip install -r requirements.txt

# Run tests (no pytest - use direct execution)
python tests/test_critical.py       # 23 bug-prevention tests
python tests/test_comprehensive.py  # 85 module tests
python tests/test_acr_revolution.py # 47 ACR Revolution tests
python tests/test_holy_trinity.py   # 29 Holy Trinity tests
python tests/test_acr_runtime.py    # 42 unified API tests
python tests/test_runtime.py        # 6 core stack tests
```

**Total: 232 tests across 9 test files. No linting/typechecking configured.**

## Architecture

### Import Pattern (Critical)
Runtime modules import each other using the **package prefix** (e.g., `from runtime.emulator import AnalogCell`). The `runtime/` directory is a proper installable Python package. Tests add the **project root** to `sys.path`:

```python
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
```

### Package Boundaries
- `runtime/` - Core runtime (28 Python files, populated `__init__.py`)
- `tests/` - Test suite (9 files including run_all.py)
- `hardware/` - Physical device HAL backend (ESP32 firmware, Python driver, calibration)
- `experiments/` - Experimental validation scripts
- `dashboard/` - Streamlit visualization
- `experiments/` - Experimental validation scripts
- `dashboard/` - Streamlit visualization

### Key Files (Bottom to Top)
1. `emulator.py` - `AnalogCell`, `AnalogCrossbar2D` (physical emulation)
2. `hal.py` - `RRAMDevice`, `PCMDevice`, `FeFETDevice` (hardware abstraction)
3. `vcm.py` - `VirtualConductanceManager` (weight-to-conductance mapping)
4. `isa.py` - `OpCode`, `Instruction`, `InstructionSet` (instruction architecture)
5. `device_manager.py` - `DeviceManager` (tile allocation, health tracking)
6. `scheduler.py` - `RuntimeScheduler` (instruction queue, maintenance injection)
7. `compensation_tick.py` - `CompensationTickCoprocessor` (core innovation)
8. `analog_training.py` - `AnalogLinear`, `AnalogMLP`, `AnalogTrainer` (PyTorch bridge)
9. `acr_revolution.py` - `ACR` class + complex-valued computation (legacy)
10. `acr_holy_trinity.py` - `ACR_Thermodynamic` (Langevin + Neural ODE + Crossbar, legacy)
11. `acr_runtime.py` - **`ACRRuntime`** (UNIFIED API - single entry point for all capabilities)

## Gotchas

### Dual Classes (Incompatible)
- `AnalogCell` exists in both `emulator.py` (real-valued) and `acr_revolution.py` (complex-valued)
- `CrossbarArray` exists in both `hal.py` and `acr_holy_trinity.py` (different APIs)
- `DeviceType` enum exists in both `hal.py` and `acr_revolution.py` (different values)
- `TickScheduler` exists in both `compensation_tick.py` and `tick_scheduler.py`
- `TikiTakaCorrector` exists in both `compensation_tick.py` and `tiki_taka.py`

### Weight Orientation
`AnalogLinear` transposes weights before programming:
```python
self.crossbar.program_conductances(g_conductance.T)  # Note the .T
```

### Gradient Transpose
`AnalogLinearFunction.backward` requires transpose for non-square layers:
```python
grad_input = grad_output @ g_tensor.T  # Not g_tensor
grad_weight = grad_output.T @ input    # Not input.T @ grad_output
```

### Testing Quirks
- **No pytest/unittest** - custom `TestResults` classes with `check()` helpers
- Tests are standalone scripts: `python tests/test_*.py`
- Some tests are stochastic (depend on random seeds)
- Exit code: `sys.exit(0 if success else 1)`

### Environment
- Python 3.10+
- No `.env` or environment variables required
- Dashboard: `streamlit run dashboard/app.py`

## CI/CD & Tooling

```bash
make install-dev       # pip install -e ".[dev]"
make test              # run_all.py (full suite)
make test-quick        # run_all.py --quick (core only, no torch)
make test-pytest       # pytest coverage gate (9 files, 45% gate)
make lint              # ruff check
make format            # ruff format
make typecheck         # mypy (best-effort, may have noise)
make clean             # remove caches
```

- **CI**: `.github/workflows/ci.yml` — lint + test-core (numpy) + test-full (numpy+torch) on 3.10/3.11/3.12
- **Pre-commit**: `.pre-commit-config.yaml` — trailing-whitespace, end-of-file-fixer, ruff (lint + format)

## Current State (2026-08-11)

- **361 tests green**: 235 legacy (9 files via `run_all.py`) + 126 pytest (9 files, 45% coverage gate)
- **CI gates all pass locally**: ruff clean (runtime/tests/experiments/dashboard/hardware), mypy clean on 5 core modules (exceptions, logging_config, config, schema, acr_runtime), pytest 50.87% coverage, `run_all.py --quick` torch-free, pip-audit clean (`--no-deps --disable-pip -r freeze`)
- **Version 1.1.0** (`__version__` from package metadata; `runtime/__init__.py`)
- **Structured exceptions** (`runtime/exceptions.py`): `ACRError` subclasses `RuntimeError`; connection/configuration/calibration/tile/device/instruction errors
- **HAL devices deterministic**: `RRAM/PCM/FeFETDevice` noise uses per-device seeded RNG (was global `np.random`)
- **hardware/ is a proper package** (`__init__.py` in hardware/, backends/, devices/) — `pip install -e .[hardware]` + mock-serial tests work
- **CLI entry points verified**: `acr-demo` (unified demo) and `acr-test` (suite runner, torch-free skip) work from installed console scripts
- **Makefile**: `PYTHON ?= python3` override for venvs; `make test-pytest` runs the full 9-file coverage gate
- **CI**: lint + security (pip-audit) + test-core (numpy) + test-full (numpy+torch) on 3.10/3.11/3.12 + package-smoke
- **Known legacy debt**: mypy errors in legacy modules (hal, kalman_filter, scheduler, tiki_taka, telemetry, acr_revolution, acr_holy_trinity) scoped via `ignore_errors` in pyproject — CI mypy covers the 5 core modules only
- **Specification written** (`ACR_RUNTIME_SPEC_v1.md`)
- **Whitepaper written** (`WHITEPAPER.md`)
- **Project completion: 95%** (code 90%, tests 97%, spec 85%, whitepaper 95%, tooling 100%)

## Git Conventions

- Commits: `feat:`, `docs:`, `fix:` prefix style
- Branches: `main` is the GitHub default; `master` is kept in sync
  (push both: `git push origin master main`)
- Remote: `https://github.com/JagadeeshwaranCEO/AIMC.git`
