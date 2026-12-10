---
name: radk-blender-modeling
description: Procedural stylized Roblox 3D modeling using headless Blender bpy and bmesh, PBR palette materials, explicit contact rules, UVs, and collision proxies.
---

# RADK Blender Modeling

1. Build recognizable stylized geometry in `Asset` collection using `bpy` / `bmesh` (`common_bmesh.py`) with clean bevels, functional sub-assemblies (`radk_group`, `radk_mount_target`), and simplified `Collision` proxies.
2. Declare explicit pairwise intentional contacts (`radk_allowed_contacts`) instead of blanket overlap exemptions, and declare `radk_expected_size` / `radk_expected_material` for QA verification.
3. Assign Principled BSDF materials from `radk_palette`, generate `UVMap` (`smart_project`), and ground assets at `Z = 0` (`1 stud = 0.28m`).
