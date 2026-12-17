---
name: cad-layer-audit
description: Check CAD drawing layer names, plot scales, and title-block revision numbers before exporting a permit PDF set. Use before plotting sheets or reviewing a DXF/DWG export.
---

# CAD layer audit

Verify sheet hygiene before issuing drawings to clients or municipal reviewers.

## Steps

1. Inspect the exported layer list (DXF text dump or layer table CSV) and flag any layer missing an approved prefix (`A-WALL`, `A-GLAZ`, `A-DIMS`, `A-ANNO`, `S-GRID`).
2. Confirm every viewport scale matches its sheet title block (for example `1:50` on floor plans, `1:20` on wall sections).
3. Verify the revision date and revision code match across all sheets in the set.
4. Report defects as `sheet:layer` with the exact discrepancy; do not auto-rename layers without the architect's approval.

## Do not

- Declare a drawing set compliant from a filename alone without checking the layer table and title blocks.
