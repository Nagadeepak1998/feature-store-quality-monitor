from __future__ import annotations

from collections import Counter
from typing import Any

from feature_store_quality_monitor.contracts import QualityContract
from feature_store_quality_monitor.evaluator import evaluate_rows


def evaluate_history(
    windows: list[dict[str, Any]],
    baseline_profile: dict[str, Any],
    contract: QualityContract,
) -> dict[str, Any]:
    window_reports = []
    recurring_issues: Counter[tuple[str, str]] = Counter()

    for window in windows:
        report = evaluate_rows(window["rows"], baseline_profile, contract)
        compact_report = {
            "window": window["window"],
            "status": report["status"],
            "row_count": report["row_count"],
            "failure_rate": report["failure_rate"],
            "issue_count": len(report["issues"]),
            "issues": report["issues"],
        }
        window_reports.append(compact_report)
        for issue in report["issues"]:
            recurring_issues[(issue["check"], issue["field"])] += 1

    failed_windows = [report for report in window_reports if report["status"] == "fail"]
    warning_windows = [report for report in window_reports if report["status"] == "warn"]
    consecutive_failures = _longest_status_run(window_reports, "fail")

    if failed_windows and consecutive_failures >= 2:
        status = "block"
        recommendation = "Hold feature publication and open an incident review."
    elif failed_windows:
        status = "review"
        recommendation = "Review the latest failed window before release."
    elif warning_windows:
        status = "watch"
        recommendation = "Continue release with monitoring on drift warnings."
    else:
        status = "pass"
        recommendation = "Feature batches are ready for release."

    return {
        "contract": contract.name,
        "status": status,
        "window_count": len(window_reports),
        "failed_window_count": len(failed_windows),
        "warning_window_count": len(warning_windows),
        "longest_failure_streak": consecutive_failures,
        "top_recurring_issues": [
            {"check": check, "field": field, "windows": count}
            for (check, field), count in recurring_issues.most_common(5)
        ],
        "recommendation": recommendation,
        "windows": window_reports,
    }


def render_history_markdown(review: dict[str, Any]) -> str:
    lines = [
        f"# Feature Quality History Review: {review['contract']}",
        "",
        f"- Status: `{review['status']}`",
        f"- Windows reviewed: {review['window_count']}",
        f"- Failed windows: {review['failed_window_count']}",
        f"- Longest failure streak: {review['longest_failure_streak']}",
        f"- Recommendation: {review['recommendation']}",
        "",
        "## Window Summary",
        "",
        "| Window | Status | Rows | Issues |",
        "| --- | --- | ---: | ---: |",
    ]

    for window in review["windows"]:
        lines.append(
            f"| {window['window']} | {window['status']} | "
            f"{window['row_count']} | {window['issue_count']} |"
        )

    lines.extend(["", "## Top Recurring Issues", ""])
    if review["top_recurring_issues"]:
        for issue in review["top_recurring_issues"]:
            lines.append(
                f"- `{issue['check']}` on `{issue['field']}` appeared in "
                f"{issue['windows']} window(s)."
            )
    else:
        lines.append("- No recurring issues detected.")

    lines.append("")
    return "\n".join(lines)


def _longest_status_run(reports: list[dict[str, Any]], status: str) -> int:
    longest = 0
    current = 0
    for report in reports:
        if report["status"] == status:
            current += 1
            longest = max(longest, current)
        else:
            current = 0
    return longest
