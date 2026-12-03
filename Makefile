.PHONY: install test lint build
install:
	pip install -e ".[dev]"
test:
	pytest -q
lint:
	ruff check . && ruff format --check .
build:
	adoption build
