---
name: radk-blender-export
description: GLB/FBX export, Roblox Studio budget verification, and isolated sandbox import verification.
---

# RADK Blender Export & Studio Verification

1. Export visual meshes (`Asset` collection) to `.glb` and `.fbx` (embedded textures, `Y-up`, modifiers applied) and `Collision` collection to `_collision.glb`.
2. Verify exported files with `glb_verifier.py` (`<= 10,000` tris/mesh, `<= 20 MB`, `TEXCOORD_0` present, stud dimensions = `meters / 0.28`). Watch for unbaked procedural shaders exporting as flat white `baseColorFactor: [1,1,1,1]`.
3. **Verify Material & Import Appearance in Roblox Studio**: In an isolated test place (`game.PlaceId == 0`), inspect `MeshPart`/`SurfaceAppearance`/`TextureID`/`Color` and capture `screen_capture` (`read_file`) to confirm materials look right in Studio, not only Blender, then clean up temporary instances.
