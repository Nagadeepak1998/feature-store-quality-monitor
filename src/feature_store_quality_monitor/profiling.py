from __future__ import annotations

import math
from collections import Counter
from typing import Any

from feature_store_quality_monitor.contracts import QualityContract


def _as_float(value: object) -> float | None:
    if value in ("", None):
        return None
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        return None
    if math.isnan(parsed) or math.isinf(parsed):
        return None
    return parsed


def build_profile(rows: list[dict[str, Any]], contract: QualityContract) -> dict[str, Any]:
    row_count = len(rows)
    profile: dict[str, Any] = {
        "contract": contract.name,
        "row_count": row_count,
        "numeric": {},
        "categorical": {},
    }

    for rule in contract.numeric_rules:
        values = [_as_float(row.get(rule.name)) for row in rows]
        clean_values = [value for value in values if value is not None]
        profile["numeric"][rule.name] = {
            "mean": round(sum(clean_values) / len(clean_values), 4) if clean_values else None,
            "null_rate": (
                round((len(values) - len(clean_values)) / row_count, 4) if row_count else 0
            ),
            "min": min(clean_values) if clean_values else None,
            "max": max(clean_values) if clean_values else None,
            "histogram": _numeric_histogram(clean_values, rule.min_value, rule.max_value),
        }

    for rule in contract.category_rules:
        values = [str(row.get(rule.name, "")).strip() for row in rows]
        missing = sum(1 for value in values if not value)
        counts = Counter(value for value in values if value)
        profile["categorical"][rule.name] = {
            "null_rate": round(missing / row_count, 4) if row_count else 0,
            "frequencies": {
                value: round(count / max(row_count - missing, 1), 4)
                for value, count in sorted(counts.items())
            },
        }

    return profile


def _numeric_histogram(values: list[float], min_value: float, max_value: float) -> list[float]:
    if not values:
        return [0.0] * 5
    width = (max_value - min_value) / 5
    buckets = [0] * 5
    for value in values:
        if value <= min_value:
            index = 0
        elif value >= max_value:
            index = 4
        else:
            index = min(int((value - min_value) / width), 4)
        buckets[index] += 1
    return [round(count / len(values), 4) for count in buckets]
