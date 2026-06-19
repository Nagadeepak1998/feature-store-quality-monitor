.PHONY: install test lint run sample-eval docker-build docker-up

install:
	python3 -m venv .venv
	. .venv/bin/activate && pip install --upgrade pip && pip install -e '.[dev]'

test:
	. .venv/bin/activate && pytest

lint:
	. .venv/bin/activate && ruff check .

run:
	. .venv/bin/activate && uvicorn feature_store_quality_monitor.api:app --host 0.0.0.0 --port 8000

sample-eval:
	. .venv/bin/activate && feature-quality-monitor evaluate --input samples/current_batch_bad.csv --baseline samples/baseline_profile.json --output reports/latest_report.json

docker-build:
	docker build -t feature-store-quality-monitor:local .

docker-up:
	docker compose up --build

