import json
from pathlib import Path


ROOT = Path(__file__).parents[1]


def test_generated_audit_artifacts_report_official_scope():
    metrics = json.loads((ROOT / "data" / "metrics.json").read_text(encoding="utf-8"))
    assert metrics["images_audited"] == 300
    assert metrics["source_url"] == "http://images.cocodataset.org/annotations/annotations_trainval2017.zip"
    assert len(metrics["source_sha256"]) == 64
    assert metrics["annotations_audited"] > 0
    assert 1 <= metrics["represented_categories"] <= 80


def test_readme_matches_audit_metrics_and_scope():
    metrics = json.loads((ROOT / "data" / "metrics.json").read_text(encoding="utf-8"))
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for key in ["images_audited", "annotations_audited", "represented_categories"]:
        assert str(metrics[key]) in readme
    for phrase in [
        "Independent portfolio audit",
        "first 300",
        "images.cocodataset.org",
        "Reproduce",
        "structural validation does not prove semantic label correctness",
    ]:
        assert phrase.lower() in readme.lower()
