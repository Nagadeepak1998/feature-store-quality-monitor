.PHONY: install test lint run sample-eval history-report publication-report consistency-report docker-build docker-up

install:
	python3 -m venv .venv
	. .venv/bin/activate && pip install --upgrade pip && pip install -e '.[dev]'

test:
	. .venv/bin/activate && PYTHONPATH=src pytest

lint:
	. .venv/bin/activate && PYTHONPATH=src ruff check .

run:
	. .venv/bin/activate && PYTHONPATH=src uvicorn feature_store_quality_monitor.api:app --host 0.0.0.0 --port 8000

sample-eval:
	. .venv/bin/activate && PYTHONPATH=src python -m feature_store_quality_monitor.cli evaluate --input samples/current_batch_bad.csv --baseline samples/baseline_profile.json --output reports/latest_report.json

history-report:
	. .venv/bin/activate && PYTHONPATH=src python -m feature_store_quality_monitor.cli history --manifest samples/history_manifest.json --baseline samples/baseline_profile.json --output reports/history_review.json --markdown-output reports/history_review.md

publication-report:
	. .venv/bin/activate && PYTHONPATH=src python -m feature_store_quality_monitor.cli publication --manifest samples/publication_manifest.json --output reports/publication_review.json --markdown-output reports/publication_review.md

consistency-report:
	. .venv/bin/activate && PYTHONPATH=src python -m feature_store_quality_monitor.cli consistency --manifest samples/consistency_manifest.json --output reports/consistency_review.json --markdown-output reports/consistency_review.md

docker-build:
	docker build -t feature-store-quality-monitor:local .

docker-up:
	docker compose up --build
