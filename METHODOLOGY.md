# Methodology

## Source and deterministic selection

The build uses the official COCO 2017 train/validation annotation archive:

`http://images.cocodataset.org/annotations/annotations_trainval2017.zip`

Only `annotations/instances_val2017.json` is read. Images are sorted by numeric ID, and the first 300 records define the audit scope. All annotations linked to those image IDs are included.

## Validation rules

Each annotation is checked for required fields; integer IDs; category membership; bounding-box shape, numeric values, positive dimensions, and image bounds; non-negative area; and a valid crowd flag. Duplicate annotation IDs are detected across the selected slice.

## Outputs

- The image manifest records dimensions, annotation counts, and issue counts.
- The issue log records one row per rule violation.
- The sample JSON exposes a small set of structural fields without raw images.
- Metrics include the source URL and archive SHA-256 so a reviewer can identify the exact input.

## Interpretation

The implemented checks answer whether records satisfy explicit structural constraints. They do not inspect pixels, judge category semantics, or measure box tightness. Those questions require human visual QA or additional computer-vision checks.
