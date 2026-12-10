---
name: radk-blender-art-review
description: Independent artistic quality review separating Technical QA from Artistic QA, scoring silhouette, proportions, functional readability, and reference alignment.
---

# RADK Blender Artistic Review

1. **Separate Technical QA from Artistic QA**: Never confuse technical correctness with artistic quality; passing geometry checks (`technical_qa: PASS`) NEVER qualifies an asset as production-ready.
2. **Prototype Gate**: Approve the prototype's reference image and multi-angle renders (`after_contact_sheet.png`) before batch production. Always inspect and report the reference image and the 4-angle contact sheet separately—never merge differently sized images into a single composite image.
3. **Score 6 Dimensions (1-5)** via `artistic_qa.py`: `silhouette`, `proportions`, `functional_readability`, `material_hierarchy`, `surface_detail`, `reference_alignment` (each must be `>= 4` with zero unresolved visual flaws).
4. **Studio Material Check**: Verify material appearance in **Roblox Studio** (`SurfaceAppearance`, `TextureID`, `Color`, `screen_capture`), not only Blender EEVEE.
