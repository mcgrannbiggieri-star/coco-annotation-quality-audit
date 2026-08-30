# Limitations

- The audit covers a deterministic 300-image slice, not the full COCO validation dataset.
- Passing structural checks does not establish semantic accuracy, completeness, or bounding-box quality.
- Area is checked for type and sign, but segmentation-derived area is not recomputed.
- The audit does not download images, so it cannot compare annotations with pixels.
- The selected slice represents 77 categories; results should not be generalized to every category or dataset split.
- COCO is a research dataset; this repository demonstrates an audit workflow rather than a production annotation-operations system.
