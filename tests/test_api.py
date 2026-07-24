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


def test_api_history_review_and_metrics() -> None:
    client = TestClient(app)
    good_rows = load_csv_rows(ROOT / "samples/current_batch_good.csv")
    bad_rows = load_csv_rows(ROOT / "samples/current_batch_bad.csv")
    baseline = load_json(ROOT / "samples/baseline_profile.json")

    response = client.post(
        "/history",
        json={
            "baseline_profile": baseline,
            "windows": [
                {"window": "2026-06-25", "rows": good_rows},
                {"window": "2026-06-26", "rows": bad_rows},
                {"window": "2026-06-27", "rows": bad_rows},
            ],
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] == "block"
    metrics = client.get("/metrics")
    assert "feature_quality_history_reviews_total" in metrics.text


def test_api_publication_review_and_metrics() -> None:
    client = TestClient(app)
    manifest = load_json(ROOT / "samples/publication_manifest.json")

    response = client.post("/publication", json=manifest)

    assert response.status_code == 200
    assert response.json()["status"] == "block"
    assert response.json()["blocked_feature_set_count"] == 2
    metrics = client.get("/metrics")
    assert "feature_publication_reviews_total" in metrics.text


def test_api_consistency_review_and_metrics() -> None:
    client = TestClient(app)
    manifest = load_json(ROOT / "samples/consistency_manifest.json")

    response = client.post("/consistency", json=manifest)

    assert response.status_code == 200
    assert response.json()["status"] == "block"
    assert response.json()["mismatch_count"] == 1
    metrics = client.get("/metrics")
    assert "feature_consistency_reviews_total" in metrics.text
