.PHONY: build lint format format-check test validate run clean mongo-up

# Integration tests expect MongoDB at MONGODB_URL (default mongodb://127.0.0.1:27017).
# Start the local container with: make mongo-up

PYTHON ?= python3
VENV ?= .venv
PY := $(VENV)/bin/python
PIP := $(VENV)/bin/pip
RUFF := $(VENV)/bin/ruff
MYPY := $(VENV)/bin/mypy
PYTEST := $(VENV)/bin/pytest

export JWT_SECRET_KEY ?= test-jwt-secret-key-at-least-32-chars-long-for-makefile
export MONGODB_DATABASE ?= trfc_test
export MONGODB_URL ?= mongodb://127.0.0.1:27017

build:
	$(PYTHON) -m venv $(VENV)
	$(PIP) install -U pip
	$(PIP) install -e ".[dev]"

lint:
	$(RUFF) check app tests

format:
	$(RUFF) format app tests

format-check:
	$(RUFF) format --check app tests

mongo-up:
	docker compose up -d

test:
	$(PYTEST) --cov=app --cov-report=term-missing --cov-fail-under=95 -q

validate: lint format-check
	$(MYPY) app
	$(MAKE) test

run:
	$(PY) -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

clean:
	rm -rf $(VENV) .pytest_cache .ruff_cache .mypy_cache htmlcov .coverage
