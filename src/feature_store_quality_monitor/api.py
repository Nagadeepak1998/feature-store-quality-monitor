from __future__ import annotations

from pathlib import Path
from time import perf_counter
from typing import Any

from fastapi import FastAPI, Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from pydantic import BaseModel, Field

from feature_store_quality_monitor.consistency import evaluate_consistency
from feature_store_quality_monitor.contracts import SUPPORT_TICKET_FEATURE_CONTRACT
from feature_store_quality_monitor.evaluator import evaluate_rows
from feature_store_quality_monitor.history import evaluate_history
from feature_store_quality_monitor.io import load_json
from feature_store_quality_monitor.metrics import (
    EVALUATION_LATENCY_SECONDS,
    record_consistency_review,
    record_history_review,
    record_publication_review,
    record_report,
)
from feature_store_quality_monitor.publication import evaluate_publication

app = FastAPI(
    title="Feature Store Quality Monitor",
    version="0.2.0",
    description="Evaluates ML feature batches for schema, quality, and drift issues.",
)


class EvaluationRequest(BaseModel):
    rows: list[dict[str, Any]] = Field(..., min_length=1)
    baseline_profile: dict[str, Any] | None = None


class HistoryWindow(BaseModel):
    window: str
    rows: list[dict[str, Any]] = Field(..., min_length=1)


class HistoryRequest(BaseModel):
    windows: list[HistoryWindow] = Field(..., min_length=1)
    baseline_profile: dict[str, Any] | None = None


class PublicationRequest(BaseModel):
    reference_time: str
    feature_sets: list[dict[str, Any]] = Field(..., min_length=1)


class ConsistencyRequest(BaseModel):
    feature_view: str
    entity_key: str
    features: list[str] = Field(..., min_length=1)
    absolute_tolerance: float = Field(..., ge=0)
    offline_rows: list[dict[str, Any]] = Field(..., min_length=1)
    online_rows: list[dict[str, Any]] = Field(..., min_length=1)
    lineage: dict[str, Any]


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok", "contract": SUPPORT_TICKET_FEATURE_CONTRACT.name}


@app.post("/evaluate")
def evaluate(request: EvaluationRequest) -> dict[str, Any]:
    started = perf_counter()
    baseline = request.baseline_profile or load_json_path_default()
    report = evaluate_rows(request.rows, baseline, SUPPORT_TICKET_FEATURE_CONTRACT)
    EVALUATION_LATENCY_SECONDS.observe(perf_counter() - started)
    record_report(report)
    return report


@app.post("/history")
def history(request: HistoryRequest) -> dict[str, Any]:
    baseline = request.baseline_profile or load_json_path_default()
    windows = [window.model_dump() for window in request.windows]
    review = evaluate_history(windows, baseline, SUPPORT_TICKET_FEATURE_CONTRACT)
    record_history_review(review)
    return review


@app.post("/publication")
def publication(request: PublicationRequest) -> dict[str, Any]:
    review = evaluate_publication(request.model_dump())
    record_publication_review(review)
    return review


@app.post("/consistency")
def consistency(request: ConsistencyRequest) -> dict[str, Any]:
    review = evaluate_consistency(request.model_dump())
    record_consistency_review(review)
    return review


@app.get("/metrics")
def metrics() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


def load_json_path_default() -> dict[str, Any]:
    return load_json(Path("samples/baseline_profile.json"))
