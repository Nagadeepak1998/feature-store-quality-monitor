from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from feature_store_quality_monitor.api import app
from feature_store_quality_monitor.io import load_csv_rows, load_json

ROOT = Path(__file__).resolve().parents[1]


def test_api_evaluate_and_metrics() -> None:
    client = TestClient(app)
    rows = load_csv_rows(ROOT / "samples/current_batch_good.csv")
    baseline = load_json(ROOT / "samples/baseline_profile.json")

    response = client.post("/evaluate", json={"rows": rows, "baseline_profile": baseline})

    assert response.status_code == 200
    assert response.json()["status"] == "pass"
    metrics = client.get("/metrics")
    assert "feature_quality_evaluations_total" in metrics.text

