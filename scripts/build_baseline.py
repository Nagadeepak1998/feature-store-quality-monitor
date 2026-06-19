from __future__ import annotations

from pathlib import Path

from feature_store_quality_monitor.contracts import SUPPORT_TICKET_FEATURE_CONTRACT
from feature_store_quality_monitor.io import load_csv_rows, write_json
from feature_store_quality_monitor.profiling import build_profile


def main() -> int:
    rows = load_csv_rows(Path("samples/baseline_features.csv"))
    profile = build_profile(rows, SUPPORT_TICKET_FEATURE_CONTRACT)
    write_json(Path("samples/baseline_profile.json"), profile)
    print("wrote samples/baseline_profile.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

