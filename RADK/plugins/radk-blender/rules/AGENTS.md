# RADK Blender Rules

## Default Reference-Driven Workflow
- **Reference-driven modeling is the default workflow** for all new asset categories: **Reference -> Shape decomposition -> Blockout -> Modeling -> Render -> Visual review -> Fix -> Re-render -> Edit-Mode Avatar Scale Check (Blocky 2012 rig)**.
- Automatically find/generate suitable references or use provided concept sheets efficiently before modeling; never commit copyrighted third-party references to the public repository without permission (keep local references in gitignored `evidence/` or `references_local/`).
- **Prototype before batch**: build one prototype first, compare its renders against the reference, and refine geometry, construction, proportions, and materials before batch production.
- Reuse approved design references and modular components across related assets.

## Technical QA vs Artistic QA & Studio Verification
- Never confuse technical correctness with artistic quality; passing geometry checks alone NEVER qualifies an asset as production-ready.
- Never treat automated geometry checks as a substitute for visual inspection; render and inspect every asset from multiple angles (`read_file` on contact sheets).
- **Present reference and 4-angle renders separately**: When reporting or displaying visual evidence in chat or artifacts, always show the reference image and the 4-angle asset contact sheet as separate images — never merge/stitch two differently sized images together, as this shrinks the 4-angle asset views and makes them hard to inspect.
- Check geometry, clipping/buried parts, z-fighting, disconnected components, proportions, materials, colors, silhouette, and functional design.
- **Verify material appearance in Roblox Studio, not only Blender** (check `SurfaceAppearance`, `TextureID`, and `Color` via Studio `screen_capture`).
- **Edit-Mode Avatar Scale Check (No Playtest for Sizing)**: Measure real in-game scale in Studio **Edit Mode** directly in the user's active target place by spawning Roblox Studio's classic **2012 Blocky Avatar rig (`R6`, `4 × 5 × 1` studs)** directly beside the asset (`blender_build_studio_scale_check` / `studio_import_verify.py`), capturing a framed `screen_capture` to visually verify human-scale proportions, and cleaning up temporary instances afterwards — never launch Playtest just to measure asset dimensions.
- Replace blanket overlap exemptions with explicit, localized pairwise intentional-contact rules (`radk_allowed_contacts`).
- Automatically fix detected technical or artistic defects within scope and re-render until quality is acceptable; never ask for permission to fix ordinary defects.
- If defects remain unresolved, mark the asset as `FAIL`, never `PASS`.

## Roblox Asset Budgets & Studio Safety
- Keep each exported mesh under `10,000` triangles (`4,000` recommended), `<= 20 MB` GLB/FBX, with valid `TEXCOORD_0` UVs and a simplified `Collision` proxy.
- Work directly in the user's confirmed active Studio place (no separate dummy `PlaceId == 0` place required); always clean up temporary scale rigs/proxies and record `ChangeHistoryService:SetWaypoint`.
- Use `Roblox_Studio` MCP and `radk-blender-mcp` exclusively.
