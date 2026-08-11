.PHONY: install install-dev test test-quick test-pytest lint typecheck format clean

PYTHON ?= python3

install:
	$(PYTHON) -m pip install -e .

install-dev:
	$(PYTHON) -m pip install -e ".[dev]"

test:
	$(PYTHON) tests/run_all.py

test-quick:
	$(PYTHON) tests/run_all.py --quick

test-pytest:
	$(PYTHON) -m pytest tests/test_exceptions.py tests/test_config.py \
		tests/test_schema_contract.py tests/test_hardware_mock.py \
		tests/test_runtime.py tests/test_2d_mvm.py tests/test_pulse_compiler.py \
		tests/test_pulse_compiler_improved.py tests/test_core_units.py \
		--cov=runtime --cov-fail-under=45

lint:
	ruff check runtime/ tests/ experiments/ dashboard/ hardware/

typecheck:
	mypy runtime/exceptions.py runtime/logging_config.py runtime/config.py \
		runtime/schema.py runtime/acr_runtime.py

format:
	ruff format runtime/ tests/ experiments/ dashboard/ hardware/

clean:
	rm -rf __pycache__ */__pycache__ */*/__pycache__
	rm -rf .pytest_cache
	rm -rf *.egg-info
	find . -name "*.pyc" -delete
	find . -name ".coverage" -delete
	find . -name "coverage.*" -delete
