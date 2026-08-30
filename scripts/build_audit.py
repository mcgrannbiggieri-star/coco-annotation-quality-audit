from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
import tempfile
import zipfile
from pathlib import Path

import requests

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT))
from src.coco_qa import audit_dataset, collect_issues


SOURCE_URL = "http://images.cocodataset.org/annotations/annotations_trainval2017.zip"
ARCHIVE_MEMBER = "annotations/instances_val2017.json"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_archive(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with requests.get(SOURCE_URL, stream=True, timeout=120) as response:
        response.raise_for_status()
        with path.open("wb") as handle:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    handle.write(chunk)


def load_instances(archive_path: Path) -> dict:
    with zipfile.ZipFile(archive_path) as archive:
        with archive.open(ARCHIVE_MEMBER) as source:
            return json.load(source)


def write_csv(path: Path, fields: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def build_audit(archive_path: Path, output_dir: Path, image_limit: int = 300) -> dict:
    if not archive_path.exists():
        download_archive(archive_path)
    dataset = load_instances(archive_path)
    manifest, metrics = audit_dataset(dataset, image_limit=image_limit)
    _, issues = collect_issues(dataset, image_limit=image_limit)

    output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(
        output_dir / "audit_manifest.csv",
        ["image_id", "width", "height", "annotation_count", "issue_count"],
        manifest,
    )
    write_csv(
        output_dir / "issues.csv",
        ["image_id", "annotation_id", "category_id", "issue_code"],
        issues,
    )

    selected_ids = {row["image_id"] for row in manifest}
    sample = [
        {
            key: annotation.get(key)
            for key in ["id", "image_id", "category_id", "bbox", "area", "iscrowd"]
        }
        for annotation in dataset["annotations"]
        if annotation.get("image_id") in selected_ids
    ][:25]
    (output_dir / "sample_annotations.json").write_text(
        json.dumps(sample, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    metrics.update(
        {
            "source_url": SOURCE_URL,
            "source_sha256": sha256_file(archive_path),
            "source_member": ARCHIVE_MEMBER,
            "selection_rule": f"first {image_limit} image records sorted by numeric image id",
        }
    )
    (output_dir / "metrics.json").write_text(
        json.dumps(metrics, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return metrics


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a deterministic COCO annotation QA audit")
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--image-limit", type=int, default=300)
    args = parser.parse_args()
    metrics = build_audit(args.archive, args.output, image_limit=args.image_limit)
    print(json.dumps(metrics, sort_keys=True))


if __name__ == "__main__":
    main()
