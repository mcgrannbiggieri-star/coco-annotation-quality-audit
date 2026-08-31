from __future__ import annotations

from collections import Counter, defaultdict
from numbers import Real


REQUIRED_ANNOTATION_FIELDS = {
    "id",
    "image_id",
    "category_id",
    "bbox",
    "area",
    "iscrowd",
}


def validate_annotation(
    annotation: dict, image: dict, valid_categories: set[int]
) -> list[str]:
    errors: list[str] = []
    missing = sorted(REQUIRED_ANNOTATION_FIELDS - annotation.keys())
    if missing:
        errors.append("missing_required_field")
        return errors

    for name in ("id", "image_id", "category_id"):
        if not isinstance(annotation[name], int) or isinstance(annotation[name], bool):
            errors.append(f"{name}_not_integer")

    if annotation.get("image_id") != image.get("id"):
        errors.append("image_id_mismatch")
    if annotation.get("category_id") not in valid_categories:
        errors.append("unknown_category_id")

    bbox = annotation.get("bbox")
    if not isinstance(bbox, (list, tuple)) or len(bbox) != 4 or not all(
        isinstance(value, Real) and not isinstance(value, bool) for value in bbox
    ):
        errors.append("bbox_invalid_shape")
    else:
        x, y, width, height = bbox
        if width <= 0 or height <= 0:
            errors.append("bbox_non_positive")
        if x < 0 or y < 0 or x + width > image["width"] or y + height > image["height"]:
            errors.append("bbox_out_of_bounds")

    area = annotation.get("area")
    if not isinstance(area, Real) or isinstance(area, bool):
        errors.append("area_not_numeric")
    elif area < 0:
        errors.append("area_negative")

    if annotation.get("iscrowd") not in (0, 1):
        errors.append("iscrowd_invalid")
    return errors


def collect_issues(dataset: dict, image_limit: int = 300) -> tuple[list[dict], list[dict]]:
    selected_images = sorted(dataset.get("images", []), key=lambda row: row["id"])[:image_limit]
    selected_by_id = {image["id"]: image for image in selected_images}
    valid_categories = {row["id"] for row in dataset.get("categories", [])}
    selected_annotations = [
        annotation
        for annotation in dataset.get("annotations", [])
        if annotation.get("image_id") in selected_by_id
    ]
    selected_annotations.sort(key=lambda row: (row.get("image_id", -1), row.get("id", -1)))
    id_counts = Counter(annotation.get("id") for annotation in selected_annotations)

    issues: list[dict] = []
    annotations_by_image: dict[int, list[dict]] = defaultdict(list)
    for annotation in selected_annotations:
        image = selected_by_id[annotation["image_id"]]
        codes = validate_annotation(annotation, image, valid_categories)
        if id_counts[annotation.get("id")] > 1:
            codes.append("duplicate_annotation_id")
        codes = sorted(set(codes))
        annotations_by_image[image["id"]].append(annotation)
        for code in codes:
            issues.append(
                {
                    "image_id": image["id"],
                    "annotation_id": annotation.get("id"),
                    "category_id": annotation.get("category_id"),
                    "issue_code": code,
                }
            )

    issue_counts_by_image = Counter(row["image_id"] for row in issues)
    manifest = [
        {
            "image_id": image["id"],
            "width": image["width"],
            "height": image["height"],
            "annotation_count": len(annotations_by_image[image["id"]]),
            "issue_count": issue_counts_by_image[image["id"]],
        }
        for image in selected_images
    ]
    return manifest, issues


def audit_dataset(dataset: dict, image_limit: int = 300) -> tuple[list[dict], dict]:
    manifest, issues = collect_issues(dataset, image_limit=image_limit)
    selected_image_ids = {row["image_id"] for row in manifest}
    selected_annotations = [
        row for row in dataset.get("annotations", []) if row.get("image_id") in selected_image_ids
    ]
    issue_counts = Counter(row["issue_code"] for row in issues)
    affected_annotations = {
        (row["image_id"], row["annotation_id"]) for row in issues
    }
    represented_categories = {
        row.get("category_id") for row in selected_annotations if row.get("category_id") is not None
    }
    metrics = {
        "images_audited": len(manifest),
        "annotations_audited": len(selected_annotations),
        "represented_categories": len(represented_categories),
        "annotations_with_issues": len(affected_annotations),
        "total_issues": len(issues),
        "issue_counts": dict(sorted(issue_counts.items())),
    }
    return manifest, metrics
