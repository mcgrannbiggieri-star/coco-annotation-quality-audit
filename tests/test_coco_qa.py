import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
from src.coco_qa import audit_dataset, validate_annotation


IMAGE = {"id": 1, "width": 100, "height": 80}


def test_rejects_out_of_bounds_box():
    annotation = {
        "id": 9,
        "image_id": 1,
        "category_id": 2,
        "bbox": [95, 70, 10, 20],
        "area": 200,
        "iscrowd": 0,
    }
    assert "bbox_out_of_bounds" in validate_annotation(annotation, IMAGE, {2})


def test_rejects_non_positive_box_dimensions():
    annotation = {
        "id": 9,
        "image_id": 1,
        "category_id": 2,
        "bbox": [10, 10, 0, 20],
        "area": 0,
        "iscrowd": 0,
    }
    assert "bbox_non_positive" in validate_annotation(annotation, IMAGE, {2})


def test_accepts_valid_annotation():
    annotation = {
        "id": 10,
        "image_id": 1,
        "category_id": 2,
        "bbox": [10, 10, 20, 30],
        "area": 600,
        "iscrowd": 0,
    }
    assert validate_annotation(annotation, IMAGE, {2}) == []


def fixture_dataset_with_unsorted_images():
    return {
        "images": [
            {"id": 2, "width": 50, "height": 50, "file_name": "2.jpg"},
            {"id": 1, "width": 100, "height": 80, "file_name": "1.jpg"},
            {"id": 3, "width": 40, "height": 40, "file_name": "3.jpg"},
        ],
        "categories": [{"id": 1, "name": "one"}, {"id": 2, "name": "two"}],
        "annotations": [
            {"id": 1, "image_id": 1, "category_id": 1, "bbox": [1, 1, 10, 10], "area": 100, "iscrowd": 0},
            {"id": 2, "image_id": 1, "category_id": 2, "bbox": [20, 20, 5, 5], "area": 25, "iscrowd": 0},
            {"id": 3, "image_id": 2, "category_id": 2, "bbox": [2, 2, 8, 8], "area": 64, "iscrowd": 0},
            {"id": 4, "image_id": 3, "category_id": 1, "bbox": [3, 3, 7, 7], "area": 49, "iscrowd": 0},
        ],
    }


def test_audit_selects_first_image_ids_and_reports_actual_counts():
    manifest, metrics = audit_dataset(fixture_dataset_with_unsorted_images(), image_limit=2)
    assert [row["image_id"] for row in manifest] == [1, 2]
    assert metrics["images_audited"] == 2
    assert metrics["annotations_audited"] == 3
    assert metrics["represented_categories"] == 2
    assert metrics["annotations_with_issues"] == 0


def test_audit_flags_duplicate_annotation_ids():
    dataset = fixture_dataset_with_unsorted_images()
    dataset["annotations"][1]["id"] = 1
    manifest, metrics = audit_dataset(dataset, image_limit=2)
    assert metrics["issue_counts"]["duplicate_annotation_id"] == 2
    assert sum(row["issue_count"] for row in manifest) == 2
