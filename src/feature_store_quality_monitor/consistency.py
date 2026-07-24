from __future__ import annotations

import hashlib
import json
from typing import Any


def evaluate_consistency(manifest: dict[str, Any]) -> dict[str, Any]:
    tolerance = float(manifest["absolute_tolerance"])
    offline = _index_rows(manifest["offline_rows"], manifest["entity_key"])
    online = _index_rows(manifest["online_rows"], manifest["entity_key"])
    features = manifest["features"]
    findings: list[str] = []
    mismatches: list[dict[str, Any]] = []

    for entity_id in sorted(set(offline) | set(online)):
        if entity_id not in offline:
            findings.append(f"entity {entity_id} is missing from the offline snapshot")
            continue
        if entity_id not in online:
            findings.append(f"entity {entity_id} is missing from the online snapshot")
            continue
        for feature in features:
            offline_value = offline[entity_id].get(feature)
            online_value = online[entity_id].get(feature)
            difference = _difference(offline_value, online_value)
            if difference is None or difference > tolerance:
                mismatches.append(
                    {
                        "entity": entity_id,
                        "feature": feature,
                        "offline_value": offline_value,
                        "online_value": online_value,
                        "absolute_difference": difference,
                    }
                )

    lineage = manifest["lineage"]
    required_lineage = ("source_dataset", "transformation_commit", "registry_version", "owner")
    for field in required_lineage:
        if not str(lineage.get(field, "")).strip():
            findings.append(f"lineage is missing {field}")

    if mismatches:
        findings.append(f"{len(mismatches)} offline/online feature value mismatch(es)")

    fingerprint_payload = {
        "entity_key": manifest["entity_key"],
        "features": features,
        "offline_rows": manifest["offline_rows"],
        "online_rows": manifest["online_rows"],
        "lineage": lineage,
    }
    evidence_fingerprint = hashlib.sha256(
        json.dumps(fingerprint_payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    compared_values = len(set(offline) & set(online)) * len(features)
    status = "block" if findings else "ready"
    return {
        "status": status,
        "feature_view": manifest["feature_view"],
        "entity_key": manifest["entity_key"],
        "compared_entity_count": len(set(offline) & set(online)),
        "compared_value_count": compared_values,
        "mismatch_count": len(mismatches),
        "absolute_tolerance": tolerance,
        "lineage": lineage,
        "evidence_fingerprint": evidence_fingerprint,
        "findings": findings,
        "mismatches": mismatches,
        "recommendation": (
            "Hold feature publication until parity and lineage findings are resolved."
            if findings
            else "Offline and online values are consistent and lineage is complete."
        ),
    }


def render_consistency_markdown(review: dict[str, Any]) -> str:
    lines = [
        "# Offline/Online Feature Consistency Review",
        "",
        f"- Status: `{review['status']}`",
        f"- Feature view: `{review['feature_view']}`",
        f"- Entities compared: {review['compared_entity_count']}",
        f"- Feature values compared: {review['compared_value_count']}",
        f"- Mismatches: {review['mismatch_count']}",
        f"- Evidence fingerprint: `{review['evidence_fingerprint']}`",
        f"- Recommendation: {review['recommendation']}",
        "",
        "## Lineage",
        "",
    ]
    for field, value in review["lineage"].items():
        lines.append(f"- {field.replace('_', ' ').title()}: `{value or 'missing'}`")
    lines.extend(["", "## Findings", ""])
    lines.extend(
        [f"- {finding}." for finding in review["findings"]]
        or ["- No consistency or lineage findings."]
    )
    lines.append("")
    return "\n".join(lines)


def _index_rows(rows: list[dict[str, Any]], entity_key: str) -> dict[str, dict[str, Any]]:
    return {str(row[entity_key]): row for row in rows}


def _difference(offline_value: Any, online_value: Any) -> float | None:
    try:
        return abs(float(offline_value) - float(online_value))
    except (TypeError, ValueError):
        return 0.0 if offline_value == online_value else None
