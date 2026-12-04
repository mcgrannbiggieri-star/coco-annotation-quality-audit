# COCO Annotation Quality Audit

> **Original project completed:** 2025.<br>**Public audit edition released:** August 31, 2026.

An **independent portfolio audit** showing how deterministic rules, traceable outputs, and explicit limitations can support computer-vision annotation QA.

> **Publication context (August 2026):** This repository was published as part of a curated, privacy-safe portfolio release. Its GitHub creation date records the public release, not when every underlying task was performed.

## Verified audit scope

| Evidence unit | Result |
|---|---:|
| Images audited | 300 |
| Annotations audited | 2168 |
| Represented categories | 77 |
| Annotations with structural issues | 0 |

The scope is the **first 300** COCO 2017 validation image records sorted by numeric image ID. Those records contain 2,168 annotations across 77 represented categories. The validator found no violations of the implemented structural rules in this deterministic slice.

Zero detected structural issues is not a claim that the annotations are perfect: **structural validation does not prove semantic label correctness**. Human visual review would still be required to assess category meaning, object coverage, and bounding-box tightness.

## Checks implemented

- Required annotation fields
- Integer identifiers and valid category references
- Four-value numeric bounding boxes
- Positive bounding-box width and height
- Bounding boxes within image dimensions
- Non-negative annotation area
- Valid `iscrowd` values
- Duplicate annotation identifiers

## Published evidence

- `data/audit_manifest.csv` — one row per audited image with annotation and issue counts
- `data/issues.csv` — deterministic exception log (header-only when no issues are found)
- `data/sample_annotations.json` — 25 publication-safe annotation records; no images
- `data/metrics.json` — source URL, SHA-256, selection rule, and verified counts
- `src/coco_qa.py` — reusable validation and aggregation logic
- `scripts/build_audit.py` — download, hash, build, and export command
- `METHODOLOGY.md` and `LIMITATIONS.md` — audit contract and boundaries

## Reproduce

```bash
python -m pip install -r requirements.txt
python scripts/build_audit.py \
  --archive .cache/annotations_trainval2017.zip \
  --output data \
  --image-limit 300
python -m pytest tests -v
```

The builder downloads the official archive from `images.cocodataset.org` when the local archive is absent, records its SHA-256, extracts only the instances validation JSON, and writes sorted outputs. Raw COCO images are not downloaded or redistributed.

## License and data notice

Original code and documentation are MIT-licensed. COCO annotations and identifiers remain subject to their original terms; see `THIRD_PARTY_NOTICES.md`.
