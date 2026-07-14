from __future__ import annotations

from pathlib import Path

from feature_store_quality_monitor.contracts import SUPPORT_TICKET_FEATURE_CONTRACT
from feature_store_quality_monitor.evaluator import evaluate_rows
from feature_store_quality_monitor.history import evaluate_history, render_history_markdown
from feature_store_quality_monitor.io import load_csv_rows, load_json
from feature_store_quality_monitor.publication import (
    evaluate_publication,
    render_publication_markdown,
)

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


def test_history_review_blocks_consecutive_failed_batches() -> None:
    baseline = load_json(ROOT / "samples/baseline_profile.json")
    good_rows = load_csv_rows(ROOT / "samples/current_batch_good.csv")
    bad_rows = load_csv_rows(ROOT / "samples/current_batch_bad.csv")

    review = evaluate_history(
        [
            {"window": "2026-06-25", "rows": good_rows},
            {"window": "2026-06-26", "rows": bad_rows},
            {"window": "2026-06-27", "rows": bad_rows},
        ],
        baseline,
        SUPPORT_TICKET_FEATURE_CONTRACT,
    )

    assert review["status"] == "block"
    assert review["failed_window_count"] == 2
    assert review["longest_failure_streak"] == 2
    markdown = render_history_markdown(review)
    assert "Feature Quality History Review" in markdown
    assert "`range` on `account_age_days`" in markdown


def test_publication_review_routes_stale_and_unowned_feature_sets() -> None:
    review = evaluate_publication(load_json(ROOT / "samples/publication_manifest.json"))

    assert review["status"] == "block"
    assert review["blocked_feature_set_count"] == 2
    assert review["owners_to_notify"] == ["customer-data@company.example", "unassigned"]
    markdown = render_publication_markdown(review)
    assert "freshness SLA exceeded by 120 minute(s)" in markdown
    assert "`ticket_sentiment_hourly`: missing owner" in markdown
