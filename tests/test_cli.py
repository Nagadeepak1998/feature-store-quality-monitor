from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI_ENV = {**os.environ, "PYTHONPATH": str(ROOT / "src")}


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
        env=CLI_ENV,
        text=True,
    )

    assert result.returncode == 2
    assert "FAIL:" in result.stdout
    assert output.exists()


def test_cli_writes_history_review_and_markdown(tmp_path: Path) -> None:
    output = tmp_path / "history.json"
    markdown_output = tmp_path / "history.md"
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "feature_store_quality_monitor.cli",
            "history",
            "--manifest",
            str(ROOT / "samples/history_manifest.json"),
            "--baseline",
            str(ROOT / "samples/baseline_profile.json"),
            "--output",
            str(output),
            "--markdown-output",
            str(markdown_output),
        ],
        check=False,
        capture_output=True,
        env=CLI_ENV,
        text=True,
    )

    assert result.returncode == 2
    assert "BLOCK:" in result.stdout
    assert output.exists()
    assert "Longest failure streak" in markdown_output.read_text(encoding="utf-8")


def test_cli_writes_publication_review_and_markdown(tmp_path: Path) -> None:
    output = tmp_path / "publication.json"
    markdown_output = tmp_path / "publication.md"
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "feature_store_quality_monitor.cli",
            "publication",
            "--manifest",
            str(ROOT / "samples/publication_manifest.json"),
            "--output",
            str(output),
            "--markdown-output",
            str(markdown_output),
        ],
        check=False,
        capture_output=True,
        env=CLI_ENV,
        text=True,
    )

    assert result.returncode == 2
    assert "BLOCK: 2 blocked feature set(s)" in result.stdout
    assert output.exists()
    assert "Incident Routing" in markdown_output.read_text(encoding="utf-8")


def test_cli_writes_consistency_review_and_markdown(tmp_path: Path) -> None:
    output = tmp_path / "consistency.json"
    markdown_output = tmp_path / "consistency.md"
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "feature_store_quality_monitor.cli",
            "consistency",
            "--manifest",
            str(ROOT / "samples/consistency_manifest.json"),
            "--output",
            str(output),
            "--markdown-output",
            str(markdown_output),
        ],
        check=False,
        capture_output=True,
        env=CLI_ENV,
        text=True,
    )

    assert result.returncode == 2
    assert "BLOCK: 1 mismatch(es)" in result.stdout
    assert output.exists()
    assert "Evidence fingerprint" in markdown_output.read_text(encoding="utf-8")
