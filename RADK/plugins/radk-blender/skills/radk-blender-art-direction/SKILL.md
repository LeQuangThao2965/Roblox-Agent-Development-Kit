---
name: radk-blender-art-direction
description: Reference-driven stylized 3D modeling, concept art interpretation, shape decomposition (Primary/Secondary/Tertiary), and modular construction.
---

# RADK Blender Art Direction

1. **Default Workflow**: `Reference -> Shape decomposition -> Blockout -> Modeling -> Render -> Visual review -> Fix -> Re-render`.
2. **Efficient Reference Acquisition**: Use provided concept sheets or automatically generate/find suitable references before modeling. Never commit copyrighted third-party references to the public repo without permission (store locally in gitignored `evidence/` or `references_local/`).
3. **Prototype-First & Human-Scale Anchoring**: Anchor blockout dimensions to Roblox's classic **2012 Blocky Avatar rig (`4 × 5 × 1` studs)**, build one prototype, compare its renders against the reference, and refine geometry, construction, proportions, and materials before batch production. Reuse approved design references and modular components across related assets.
4. **Modular Construction**: Build with reusable primitives (`add_lathe_profile`, `add_swept_tube`, beveled frame rails, recessed plank panels, riveted brackets) and procedural stylized shaders (`stylized_materials.py`), maintaining 60-30-10 value/material contrast.
5. **Evidence**: Attach the local concept with the pipeline's `--reference` argument (or the MCP tool's `reference` parameter). Translate visual features into modeling or preset changes and inspect the render against the original concept.
