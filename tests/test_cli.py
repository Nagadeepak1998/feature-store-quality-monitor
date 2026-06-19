from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_cli_writes_report_and_returns_nonzero_on_failed_gate(tmp_path: Path) -> None:
    output = tmp_path / "report.json"
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "feature_store_quality_monitor.cli",
            "evaluate",
            "--input",
            str(ROOT / "samples/current_batch_bad.csv"),
            "--baseline",
            str(ROOT / "samples/baseline_profile.json"),
            "--output",
            str(output),
        ],
        check=False,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 2
    assert "FAIL:" in result.stdout
    assert output.exists()

