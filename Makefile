.PHONY: install install-dev test lint typecheck clean

install:
	pip install -e .

install-dev:
	pip install -e ".[dev]"

test:
	python tests/run_all.py

test-quick:
	python tests/run_all.py --quick

test-pytest:
	python -m pytest tests/test_runtime.py tests/test_2d_mvm.py tests/test_pulse_compiler.py -v --tb=short -W ignore::pytest.PytestReturnNotNoneWarning

lint:
	ruff check runtime/ tests/ experiments/ dashboard/

typecheck:
	mypy runtime/ tests/ --ignore-missing-imports

format:
	ruff format runtime/ tests/ experiments/ dashboard/

clean:
	rm -rf __pycache__ */__pycache__ */*/__pycache__
	rm -rf .pytest_cache
	rm -rf *.egg-info
	find . -name "*.pyc" -delete
	find . -name ".coverage" -delete
	find . -name "coverage.*" -delete
