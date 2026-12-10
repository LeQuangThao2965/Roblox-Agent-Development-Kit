---
name: radk-blender-qa
description: Multi-angle EEVEE rendering, visual inspection, and automatic repair of z-fighting, clipping, disconnected parts, proportions, UVs, colors, and functional design.
---

# RADK Blender QA

1. Follow **Build -> Render -> Inspect -> Fix -> Re-render**.
2. Never treat automated geometry checks as a substitute for visual inspection; always inspect multi-angle contact sheets (`read_file`).
3. Run `blender_inspect_and_fix` / `mesh_inspector.py` with explicit pairwise `radk_allowed_contacts` (no blanket overlap exemptions) to detect and auto-fix:
   - Clipping & buried objects (`BVHTree` + containment)
   - Z-fighting (coplanar overlapping faces)
   - Disconnected components & functional misplacement (`radk_group`, `radk_mount_target`)
   - Proportion distortion (`radk_expected_size`), inverted normals, duplicate/zero-area geometry, missing UVs
   - Off-palette materials, floating/sunk origin, over-budget tris
4. Re-render and inspect `after_contact_sheet.png`. If any defect remains unresolved, mark `FAIL`, never `PASS`.
