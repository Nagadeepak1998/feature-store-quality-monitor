from __future__ import annotations

from datetime import datetime
from typing import Any


def evaluate_publication(manifest: dict[str, Any]) -> dict[str, Any]:
    reference_time = _parse_time(manifest["reference_time"])
    feature_sets = []

    for feature_set in manifest["feature_sets"]:
        materialized_at = _parse_time(feature_set["materialized_at"])
        age_minutes = int((reference_time - materialized_at).total_seconds() / 60)
        sla_minutes = int(feature_set["freshness_sla_minutes"])
        owner = str(feature_set.get("owner", "")).strip()
        reasons = []
        if not owner:
            reasons.append("missing owner")
        if age_minutes > sla_minutes:
            reasons.append(f"freshness SLA exceeded by {age_minutes - sla_minutes} minute(s)")

        feature_sets.append(
            {
                "name": feature_set["name"],
                "owner": owner or "unassigned",
                "materialized_at": feature_set["materialized_at"],
                "age_minutes": age_minutes,
                "freshness_sla_minutes": sla_minutes,
                "status": "block" if reasons else "ready",
                "reasons": reasons,
            }
        )

    blocked = [feature_set for feature_set in feature_sets if feature_set["status"] == "block"]
    owners = sorted({feature_set["owner"] for feature_set in blocked})
    status = "block" if blocked else "ready"
    recommendation = (
        "Hold publication and notify the listed feature owners."
        if blocked
        else "Feature sets meet ownership and freshness requirements."
    )
    return {
        "status": status,
        "reference_time": manifest["reference_time"],
        "feature_set_count": len(feature_sets),
        "blocked_feature_set_count": len(blocked),
        "owners_to_notify": owners,
        "recommendation": recommendation,
        "feature_sets": feature_sets,
    }


def render_publication_markdown(review: dict[str, Any]) -> str:
    lines = [
        "# Feature Publication Readiness Review",
        "",
        f"- Status: `{review['status']}`",
        f"- Reference time: {review['reference_time']}",
        f"- Feature sets reviewed: {review['feature_set_count']}",
        f"- Blocked feature sets: {review['blocked_feature_set_count']}",
        f"- Recommendation: {review['recommendation']}",
        "",
        "## Feature Set Summary",
        "",
        "| Feature set | Owner | Age (minutes) | SLA (minutes) | Status |",
        "| --- | --- | ---: | ---: | --- |",
    ]
    for feature_set in review["feature_sets"]:
        lines.append(
            f"| {feature_set['name']} | {feature_set['owner']} | "
            f"{feature_set['age_minutes']} | {feature_set['freshness_sla_minutes']} | "
            f"{feature_set['status']} |"
        )

    lines.extend(["", "## Incident Routing", ""])
    if review["owners_to_notify"]:
        lines.append(f"- Notify: {', '.join(review['owners_to_notify'])}")
        for feature_set in review["feature_sets"]:
            for reason in feature_set["reasons"]:
                lines.append(f"- `{feature_set['name']}`: {reason}.")
    else:
        lines.append("- No incident routing required.")
    lines.append("")
    return "\n".join(lines)


def _parse_time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("timestamps must include a timezone")
    return parsed
