from feature_store_quality_monitor.consistency import evaluate_consistency


def manifest() -> dict:
    return {
        "feature_view": "routing_v1",
        "entity_key": "id",
        "features": ["score", "tier"],
        "absolute_tolerance": 0.01,
        "offline_rows": [{"id": "1", "score": 0.5, "tier": "pro"}],
        "online_rows": [{"id": "1", "score": 0.505, "tier": "pro"}],
        "lineage": {
            "source_dataset": "lake.features",
            "transformation_commit": "abc1234",
            "registry_version": "v1",
            "owner": "ml-platform",
        },
    }


def test_consistency_ready_within_tolerance_and_complete_lineage() -> None:
    review = evaluate_consistency(manifest())

    assert review["status"] == "ready"
    assert review["mismatch_count"] == 0
    assert len(review["evidence_fingerprint"]) == 64


def test_consistency_blocks_mismatch_and_missing_lineage() -> None:
    request = manifest()
    request["online_rows"][0]["score"] = 0.7
    request["lineage"]["owner"] = ""

    review = evaluate_consistency(request)

    assert review["status"] == "block"
    assert review["mismatch_count"] == 1
    assert "lineage is missing owner" in review["findings"]
