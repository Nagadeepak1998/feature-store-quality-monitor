from __future__ import annotations

from prometheus_client import Counter, Histogram

EVALUATIONS_TOTAL = Counter(
    "feature_quality_evaluations_total",
    "Feature quality evaluations by status.",
    ["status"],
)

ISSUES_TOTAL = Counter(
    "feature_quality_issues_total",
    "Feature quality issues by severity and check.",
    ["severity", "check"],
)

EVALUATION_LATENCY_SECONDS = Histogram(
    "feature_quality_evaluation_latency_seconds",
    "Time spent evaluating a feature batch.",
)


def record_report(report: dict[str, object]) -> None:
    status = str(report.get("status", "unknown"))
    EVALUATIONS_TOTAL.labels(status=status).inc()
    for issue in report.get("issues", []):
        if isinstance(issue, dict):
            ISSUES_TOTAL.labels(
                severity=str(issue.get("severity", "unknown")),
                check=str(issue.get("check", "unknown")),
            ).inc()

