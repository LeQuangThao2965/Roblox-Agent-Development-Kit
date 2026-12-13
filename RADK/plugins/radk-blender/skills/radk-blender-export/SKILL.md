---
name: radk-blender-export
description: GLB/FBX export, Roblox Studio budget verification, and isolated sandbox import verification.
---

# RADK Blender Export & Studio Verification

1. Export visual meshes (`Asset` collection) to `.glb` and `.fbx` (embedded textures, `Y-up`, modifiers applied) and `Collision` collection to `_collision.glb`.
2. Verify exported files with `glb_verifier.py` (`<= 10,000` tris/mesh, `<= 20 MB`, `TEXCOORD_0` present, stud dimensions = `meters / 0.28`). Watch for unbaked procedural shaders exporting as flat white `baseColorFactor: [1,1,1,1]`.
3. **Edit-Mode 2012 Blocky Avatar Scale Check (No Playtest)**: In an isolated test place (`game.PlaceId == 0`, `Edit` mode), run `blender_build_studio_scale_check` (which spawns the asset beside Roblox Studio's classic **2012 Blocky R6 rig, `4 × 5 × 1` studs** via `Players:CreateHumanoidModelFromDescriptionAsync(..., Enum.HumanoidRigType.R6)`), capture a framed `screen_capture` (`read_file`) to verify human-scale proportions (`heightToRigRatio`) and materials (`SurfaceAppearance`, `TextureID`, `Color`), then run `cleanup_luau`. Never launch Playtest just to measure asset dimensions.
