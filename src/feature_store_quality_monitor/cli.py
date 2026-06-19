from __future__ import annotations

import argparse
from pathlib import Path

from feature_store_quality_monitor.contracts import SUPPORT_TICKET_FEATURE_CONTRACT
from feature_store_quality_monitor.evaluator import evaluate_rows
from feature_store_quality_monitor.io import load_csv_rows, load_json, write_json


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
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
