from __future__ import annotations

import argparse
from pathlib import Path

from feature_store_quality_monitor.consistency import (
    evaluate_consistency,
    render_consistency_markdown,
)
from feature_store_quality_monitor.contracts import SUPPORT_TICKET_FEATURE_CONTRACT
from feature_store_quality_monitor.evaluator import evaluate_rows
from feature_store_quality_monitor.history import evaluate_history, render_history_markdown
from feature_store_quality_monitor.io import load_csv_rows, load_json, write_json, write_text
from feature_store_quality_monitor.publication import (
    evaluate_publication,
    render_publication_markdown,
)


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate a feature batch against quality gates.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    evaluate = subparsers.add_parser("evaluate")
    evaluate.add_argument(
        "--input",
        required=True,
        type=Path,
        help="CSV feature batch to evaluate.",
    )
    evaluate.add_argument("--baseline", required=True, type=Path, help="Baseline profile JSON.")
    evaluate.add_argument("--output", required=True, type=Path, help="Report JSON output path.")

    history = subparsers.add_parser("history")
    history.add_argument(
        "--manifest",
        required=True,
        type=Path,
        help="JSON file with windows and batch_path values.",
    )
    history.add_argument("--baseline", required=True, type=Path, help="Baseline profile JSON.")
    history.add_argument("--output", required=True, type=Path, help="Review JSON output path.")
    history.add_argument("--markdown-output", type=Path, help="Optional Markdown report path.")

    publication = subparsers.add_parser("publication")
    publication.add_argument("--manifest", required=True, type=Path)
    publication.add_argument("--output", required=True, type=Path)
    publication.add_argument("--markdown-output", type=Path)

    consistency = subparsers.add_parser("consistency")
    consistency.add_argument("--manifest", required=True, type=Path)
    consistency.add_argument("--output", required=True, type=Path)
    consistency.add_argument("--markdown-output", type=Path)

    args = parser.parse_args()
    if args.command == "evaluate":
        rows = load_csv_rows(args.input)
        baseline = load_json(args.baseline)
        report = evaluate_rows(rows, baseline, SUPPORT_TICKET_FEATURE_CONTRACT)
        write_json(args.output, report)
        print(
            f"{report['status'].upper()}: "
            f"{len(report['issues'])} issue(s) across {report['row_count']} rows"
        )
        return 2 if report["status"] == "fail" else 0
    if args.command == "history":
        manifest = load_json(args.manifest)
        windows = [
            {
                "window": window["window"],
                "rows": load_csv_rows(args.manifest.parent / window["batch_path"]),
            }
            for window in manifest["windows"]
        ]
        baseline = load_json(args.baseline)
        review = evaluate_history(windows, baseline, SUPPORT_TICKET_FEATURE_CONTRACT)
        write_json(args.output, review)
        if args.markdown_output:
            write_text(args.markdown_output, render_history_markdown(review))
        print(
            f"{review['status'].upper()}: "
            f"{review['failed_window_count']} failed window(s) across "
            f"{review['window_count']} reviewed"
        )
        return 2 if review["status"] in {"block", "review"} else 0
    if args.command == "publication":
        review = evaluate_publication(load_json(args.manifest))
        write_json(args.output, review)
        if args.markdown_output:
            write_text(args.markdown_output, render_publication_markdown(review))
        print(
            f"{review['status'].upper()}: "
            f"{review['blocked_feature_set_count']} blocked feature set(s) across "
            f"{review['feature_set_count']} reviewed"
        )
        return 2 if review["status"] == "block" else 0
    if args.command == "consistency":
        review = evaluate_consistency(load_json(args.manifest))
        write_json(args.output, review)
        if args.markdown_output:
            write_text(args.markdown_output, render_consistency_markdown(review))
        print(
            f"{review['status'].upper()}: "
            f"{review['mismatch_count']} mismatch(es) across "
            f"{review['compared_value_count']} feature values"
        )
        return 2 if review["status"] == "block" else 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
