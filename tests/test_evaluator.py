from __future__ import annotations

from pathlib import Path

from feature_store_quality_monitor.contracts import SUPPORT_TICKET_FEATURE_CONTRACT
from feature_store_quality_monitor.evaluator import evaluate_rows
from feature_store_quality_monitor.io import load_csv_rows, load_json

ROOT = Path(__file__).resolve().parents[1]


def test_good_batch_passes_contract() -> None:
    rows = load_csv_rows(ROOT / "samples/current_batch_good.csv")
    baseline = load_json(ROOT / "samples/baseline_profile.json")

    report = evaluate_rows(rows, baseline, SUPPORT_TICKET_FEATURE_CONTRACT)

    assert report["status"] == "pass"
    assert report["issues"] == []


def test_bad_batch_fails_for_quality_and_drift() -> None:
    rows = load_csv_rows(ROOT / "samples/current_batch_bad.csv")
    baseline = load_json(ROOT / "samples/baseline_profile.json")

    report = evaluate_rows(rows, baseline, SUPPORT_TICKET_FEATURE_CONTRACT)

    assert report["status"] == "fail"
    checks = {(issue["check"], issue["field"]) for issue in report["issues"]}
    assert ("range", "account_age_days") in checks
    assert ("category", "plan_tier") in checks
    assert ("uniqueness", "ticket_id") in checks

