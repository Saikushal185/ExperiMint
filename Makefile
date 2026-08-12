.PHONY: setup design analyze report tui test lint clean

PY ?= python3
VENV ?= .venv
BIN := $(VENV)/bin

setup:
	$(PY) -m venv $(VENV)
	$(BIN)/pip install --upgrade pip
	$(BIN)/pip install -e ".[dev]" || $(BIN)/pip install -r requirements-dev.txt

design:
	$(BIN)/experimint design

analyze:
	$(BIN)/experimint analyze

report:
	$(BIN)/experimint report

tui:
	$(BIN)/experimint tui

test:
	$(BIN)/pytest

lint:
	$(BIN)/ruff check src tests || true

clean:
	rm -rf artifacts $(VENV) .pytest_cache **/__pycache__
