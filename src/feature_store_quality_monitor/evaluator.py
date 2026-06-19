from __future__ import annotations

import math
from collections import Counter
from typing import Any

from feature_store_quality_monitor.contracts import QualityContract
from feature_store_quality_monitor.profiling import build_profile


def evaluate_rows(
    rows: list[dict[str, Any]],
    baseline_profile: dict[str, Any],
    contract: QualityContract,
) -> dict[str, Any]:
    current_profile = build_profile(rows, contract)
    issues: list[dict[str, Any]] = []
    row_count = len(rows)

    observed_columns = set(rows[0]) if rows else set()
    missing_columns = sorted(contract.required_columns - observed_columns)
    for column in missing_columns:
        issues.append(_issue("fail", "schema", column, "required column is missing", 1.0, 0.0))

    duplicate_rate = _duplicate_rate(rows, contract.entity_key)
    if duplicate_rate > contract.max_duplicate_entity_rate:
        issues.append(
            _issue(
                "fail",
                "uniqueness",
                contract.entity_key,
                "duplicate entity keys exceed contract",
                duplicate_rate,
                contract.max_duplicate_entity_rate,
            )
        )

    for rule in contract.numeric_rules:
        values = [_safe_float(row.get(rule.name)) for row in rows]
        invalid_count = sum(1 for value in values if value is None)
        out_of_range_count = sum(
            1
            for value in values
            if value is not None and not rule.min_value <= value <= rule.max_value
        )
        null_rate = invalid_count / row_count if row_count else 0.0
        range_rate = out_of_range_count / row_count if row_count else 0.0
        if null_rate > rule.max_null_rate:
            issues.append(
                _issue(
                    "fail",
                    "null_rate",
                    rule.name,
                    "null or non-numeric rate is too high",
                    null_rate,
                    rule.max_null_rate,
                )
            )
        if range_rate > 0:
            issues.append(
                _issue(
                    "fail",
                    "range",
                    rule.name,
                    "values fall outside allowed range",
                    range_rate,
                    0.0,
                )
            )
        psi = _population_stability_index(
            baseline_profile.get("numeric", {}).get(rule.name, {}).get("histogram", []),
            current_profile.get("numeric", {}).get(rule.name, {}).get("histogram", []),
        )
        if psi > rule.max_psi:
            issues.append(
                _issue(
                    "warn",
                    "drift",
                    rule.name,
                    "numeric distribution shifted",
                    psi,
                    rule.max_psi,
                )
            )

    for rule in contract.category_rules:
        values = [str(row.get(rule.name, "")).strip() for row in rows]
        missing_count = sum(1 for value in values if not value)
        new_category_count = sum(
            1 for value in values if value and value not in rule.allowed_values
        )
        null_rate = missing_count / row_count if row_count else 0.0
        new_category_rate = new_category_count / row_count if row_count else 0.0
        if null_rate > rule.max_null_rate:
            issues.append(
                _issue(
                    "fail",
                    "null_rate",
                    rule.name,
                    "missing category rate is too high",
                    null_rate,
                    rule.max_null_rate,
                )
            )
        if new_category_rate > rule.max_new_category_rate:
            issues.append(
                _issue(
                    "fail",
                    "category",
                    rule.name,
                    "unknown category rate exceeds contract",
                    new_category_rate,
                    rule.max_new_category_rate,
                )
            )
        drift = _category_drift(
            baseline_profile.get("categorical", {}).get(rule.name, {}).get("frequencies", {}),
            Counter(value for value in values if value),
        )
        if drift > 0.25:
            issues.append(
                _issue(
                    "warn",
                    "drift",
                    rule.name,
                    "categorical distribution shifted",
                    drift,
                    0.25,
                )
            )

    failure_rate = sum(1 for issue in issues if issue["severity"] == "fail") / max(row_count, 1)
    if any(issue["severity"] == "fail" for issue in issues):
        status = "fail"
    elif issues:
        status = "warn"
    else:
        status = "pass"

    return {
        "contract": contract.name,
        "status": status,
        "row_count": row_count,
        "failure_rate": round(failure_rate, 4),
        "issues": issues,
        "profile": current_profile,
    }


def _safe_float(value: object) -> float | None:
    if value in ("", None):
        return None
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        return None
    if math.isnan(parsed) or math.isinf(parsed):
        return None
    return parsed


def _duplicate_rate(rows: list[dict[str, Any]], key: str) -> float:
    values = [str(row.get(key, "")).strip() for row in rows if str(row.get(key, "")).strip()]
    if not rows:
        return 0.0
    duplicate_count = len(values) - len(set(values))
    return duplicate_count / len(rows)


def _population_stability_index(expected: list[float], actual: list[float]) -> float:
    if not expected or not actual or len(expected) != len(actual):
        return 0.0
    total = 0.0
    for expected_pct, actual_pct in zip(expected, actual, strict=True):
        expected_safe = max(float(expected_pct), 0.0001)
        actual_safe = max(float(actual_pct), 0.0001)
        total += (actual_safe - expected_safe) * math.log(actual_safe / expected_safe)
    return round(total, 4)


def _category_drift(expected: dict[str, float], actual_counts: Counter[str]) -> float:
    total = sum(actual_counts.values())
    if not expected or not total:
        return 0.0
    categories = set(expected) | set(actual_counts)
    distance = 0.0
    for category in categories:
        expected_pct = float(expected.get(category, 0.0))
        actual_pct = actual_counts.get(category, 0) / total
        distance += abs(expected_pct - actual_pct)
    return round(distance / 2, 4)


def _issue(
    severity: str,
    check: str,
    field: str,
    message: str,
    observed: float,
    threshold: float,
) -> dict[str, Any]:
    return {
        "severity": severity,
        "check": check,
        "field": field,
        "message": message,
        "observed": round(observed, 4),
        "threshold": round(threshold, 4),
    }
