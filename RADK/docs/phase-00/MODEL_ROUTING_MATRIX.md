# RADK Phase 00 â€” Model Routing Matrix

## 1. Verified Antigravity Model Controls

1. **`invoke_subagent` Tool Schema**:
   - `Model` enum: `inherit` (default), `flash_lite`, `flash`, `pro`.
   - **Cannot** specify exact model IDs (e.g., `Gemini 4 Hydrogen`) or thinking levels (`Low`, `Medium`, `High`, `Extra`).
2. **Custom Agent YAML Frontmatter (`agents/<name>.md`)**:
   - `model` field: `inherit`, `flash`, `pro`.
   - **Cannot** specify `Gemini 4 Hydrogen` or thinking levels.
3. **Antigravity App & CLI (User / Session Level)**:
   - **Orchestrator** (Pro / Ultra / Enterprise): pairs a Planner (`Gemini 4 Neon`, `Gemini 4 Carbon`, or `Claude Opus 5.5`) with an Executor (`Gemini 4 Hydrogen` default, `Gemini 4 Neon`, or `Claude Sonnet 5.5`).
   - **Antigravity CLI** (`agy`, not installed locally): `--model gemini-4-hydrogen --effort <low|medium|high|xhigh>`.

## 2. RADK Subagent Routing Policy

| RADK Agent Role | Frontmatter `model` | `invoke_subagent` `Model` | Rationale |
| --- | --- | --- | --- |
| Primary Coordinator | User-selected (Orchestrator) | N/A | Plans, decomposes, reviews evidence. |
| `radk-researcher` | `flash` | `flash` / `flash_lite` | Fast codebase/game-tree/log lookup. |
| `radk-coder` | `inherit` | `inherit` | Follows main session Executor/Pro tier for Luau edits. |
| `radk-playtester` | `flash` | `flash` | Runs deterministic Luau test scenarios & collects JSON + screenshots. |
| `radk-blender` | `flash` | `flash` | Runs headless Blender scripts & validates GLB output. |
| `radk-reviewer` | `pro` | `pro` | Final architecture/security/physics review when needed. |
