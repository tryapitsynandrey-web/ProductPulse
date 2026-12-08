PYTHON ?= $(shell if [ -x .venv/bin/python ]; then printf ".venv/bin/python"; else printf "python"; fi)
PRODUCTPULSE ?= $(PYTHON) -m main

.PHONY: setup run reset-demo dashboard demo docker-check docker-build docker-demo docker-down status test lint format typecheck coverage ci clean-cache

setup:
	$(PYTHON) -m pip install -e ".[dev]"

run:
	PYTHONDONTWRITEBYTECODE=1 $(PRODUCTPULSE) run

reset-demo:
	PYTHONDONTWRITEBYTECODE=1 $(PRODUCTPULSE) reset-demo

dashboard:
	PYTHONDONTWRITEBYTECODE=1 $(PRODUCTPULSE) dashboard

demo: run
	PYTHONDONTWRITEBYTECODE=1 $(PRODUCTPULSE) dashboard

docker-check:
	docker compose config
	docker compose build

docker-build:
	docker compose build

docker-demo:
	docker compose up --build

docker-down:
	docker compose down

status:
	PYTHONDONTWRITEBYTECODE=1 $(PRODUCTPULSE) status

test:
	PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -m pytest

lint:
	PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -m ruff check src app tests

format:
	PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -m ruff format src app tests

typecheck:
	PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -m pyrefly check

coverage:
	PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -m pytest --cov=src --cov=app --cov-report=term-missing

ci:
	PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -m compileall -q src app tests
	PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -m ruff check src app tests
	PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -m ruff format --check src app tests
	PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -m pyrefly check
	PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -m pytest --cov=src --cov=app --cov-report=term-missing

clean-cache:
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
	rm -rf .pytest_cache .coverage
