# AI-Tools | Practical Handbook for Roblox AI Development

Read before working with RADK or any plugin in this tree. Lessons apply directly without relying on app-specific memory.

**Apps that do not auto-load `AGENTS.md`** can use this project instruction (adjust path per machine):

> Read AI-Tools/AGENTS.md, target project instructions, and relevant plugin rules and skills. Pass constraints to workers. Verify results against the live project.

Paths are relative to this file. Distinguish source code from installed copies. Follow current user requests, host permissions, and directory-specific rules. Past images, logs, references, and chats provide context only.

## 1. Before Touching a Project

1. Lock goal, scope, preserved parts, acceptance criteria, and stop gates. Survey only when asked for estimates. Respect user approval gates.
2. Reconcile the latest checkpoint, approved renders, errors, and decisions against live state. Verify old PASS claims; avoid rebuilding finished work. State missing data explicitly.
3. Choose checks that prevent past regressions before building. Pivot immediately from broken approaches. Measure ground height before cloning planters; compute intersection spans before painting road markings.
4. Record paths, properties, positions, original counts, and rollback steps. Dry-run batch transforms and check name collisions. Avoid re-running generators over manual edits.
5. Work zone by zone; approve one prototype before scaling out. **Build -> render or playtest -> observe -> fix root cause -> re-verify**. Auto-fix within scope. Ask when lacking permissions, facing major design choices, or risking data loss.

### Delegation & Token Efficiency

- Main agent owns architecture, hard diagnostics, artistic review, and final verdicts. When permitted, delegate CLI, MCP, builds, renders, playtests, and technical measurements to default-model executors. Handle small tasks directly.
- One writer per Studio session or file. Parallelize only independent work. Reuse the same worker when fixing and retesting. Never recurse delegation; run sequentially if subagents are unavailable.
- Pass goal, scope, inputs/outputs, checks, stop gates, and save permissions. Require measurements, evidence, and remaining gaps. Distinguish writing a script, running it, and verifying its result.
- Aggregate queries into compact counts plus a few path-cited exceptions. Capture screenshots only at meaningful checkpoints. Never infer quota percentages from elapsed time, object counts, or conversation length.

## 2. Choosing the Right Toolkit

Read `rules/AGENTS.md` and the needed `skills/<name>/SKILL.md` under each plugin root. Cross-check loaded host manifests.

| Plugin Root | When to Use | Skills |
| --- | --- | --- |
| `RADK/plugins/radk-core` | Studio sessions, locks, gameplay, evidence | `radk-studio-ops`, `radk-playtest`, `radk-evidence` |
| `RADK/plugins/radk-blender` | References, modeling, QA, export, scale | `radk-blender-art-direction`, `radk-blender-modeling`, `radk-blender-qa`, `radk-blender-art-review`, `radk-blender-export` |
| `RADK/plugins/radk-viewer` | GLB preview, comparisons, playtest reports | `radk-viewer-evidence` |
| `plugins/rbx-animation` | Reference-first animation, keyframe pacing, procedural motion | `rbx-animation-reference-workflow`, `rbx-keyframe-pacing`, `rbx-procedural-motion-juice` |
| `plugins/rbx-game-ui-ux` | HUD layout, input prompts, tactile UI | `rbx-hud-layout-systems`, `rbx-ui-motion-feedback` |

### When Installed Successfully but AI Cannot Use Plugins

1. Check README, manifests, Python, and launch env. Codex uses `RADK/integrations/codex/package_plugin.py` for marketplace, `install.py` for project-local. Under `scripts/`, use `package_claude_marketplace.py` for Claude Code, `install_opencode.py` for OpenCode, and `install_all.ps1` for Antigravity. Preserve existing configs; avoid duplicate registrations.
2. Five source modules may be packaged into three bundles. If Codex sees skills but lacks MCP, inspect `.codex-plugin/plugin.json`, `.mcp.json`, and server IDs (`radk_blender`, `radk_viewer`) in the actual package—never guess another host's IDs.
3. On `No module named 'mcp.server.fastmcp'`, verify the server's Python interpreter and `mcp>=1.20.0,<2`. Test real module import, server init, tool listing, and a read call—a green doctor can still miss import errors.
4. Test skill auto-selection and MCP calls in a fresh session. Check slash menu and Plugins tab separately. After moving a repo, verify absolute paths, venv, `cwd`, and rebuild packages on the copy.
5. On Windows `app runtime provisioning service is unavailable` in child CLIs, check the launcher and inherited Desktop vars (`CODEX_APP_RUNTIME_CLI_PATH`, `CODEX_WINDOWS_REGISTERED_CORE`, `CODEX_WINDOWS_SANDBOX_PACKAGE_FAMILY`). Use only sanctioned launchers, scope env changes to the child process, restore env, never weaken sandbox, and verify with a real read command.

## 3. Studio, Source Control & Safe Operations

- Always rediscover sessions via `list_roblox_studios` / `get_studio_state`. Verify `studio_id`, title, `game.Name`, `game.PlaceId`, file path, and `Edit`/`Client`/`Server`—window titles do not always match `game.Name`. Never reuse stale session IDs from logs.
- Mutate the confirmed active Studio place directly for real game tasks (assets, scale checks, animations, UI, requested playtests). Reserve `RADK/test-places/radk_playtest_sandbox.rbxlx` (`PlaceId == 0`) strictly for RADK's own internal framework self-tests. Headless Blender runs offline without Studio.
- Hold the shared lock (`RADK/core/studio_lock.py`) for the full write/playtest session; check owner/TTL before recovery. Stop Play, confirm `Edit` mode, clean temporary probes, and release the lock. Report last known state on disconnect.
- When runtime error line numbers differ from local files, compare `Edit` `Source`, `PlayerScripts` Play copy, and disk files. Check Rojo mappings, sync direction, unsaved changes, and source control (`__Rojo_SessionLock` alone does not prove active sync). Patch the true source and re-verify after stopping Play.
- Run temporary build scripts in an isolated folder and inspect before parenting into the scene. Select the exact node to move (avoid double-nested `Folder.Folder` wrappers). Inspect children before merging; delete only truly empty shells. Inventory partial successes before retrying; never fix by deleting whole trees.

## 4. World Planning & Asset Management

- **Reference-driven lot layout**: Measure lot bounds, elevation, footprints, doors, road entries, turning radii, and clearances before sizing. Inspect real functional references (plan, front, side, rear, roof, pedestrian eye-level); note any self-designed angles. Separate vehicle, pedestrian, and delivery flows. Prioritize existing kits and approved prototypes; fix silhouette/depth (doors, eaves, frames, plinths) before micro-details.
- **Explorer ownership**: Group geographically first, functionally second (`Workspace/City/Districts/<District>/<Zone>/{Buildings,Roads,Markings,Parking,PedestrianPaths,Landscape,StreetProps,Landmarks}`). Use Folders for organization, Models for grouped pivots. Keep self-contained props (curb + soil + tree) together. Box-selects can grab overpasses/highways—filter by function and check foreign-folder objects overlapping the zone.
- **Before reparenting**: Audit static paths, `WaitForChild`, name queries, direct child loops, tags, attributes, `ObjectValue`s, constraints, and clone scripts. Move whole Models without breaking joints, then verify CFrame, pivot, Size, Color, Material, collision, anchoring, part count, and duplicate names.
- **Cloning kits**: Record `KitSourcePath`, strip prototype markers/scripts/zone IDs/external constraints, preserve functional tags, and align world facing (inspect doors, signs, `SurfaceGui` normals—never assume `+Z` vs `-Z`).

## 5. Pre-Render Geometry Diagnostics

| Symptom | Fix & Re-verify |
| --- | --- |
| Center-aligned seams gap or pinch | Measure both edges, width, opposing socket normals, and deck elevation. Bridge width changes with a transition segment. Check all 4 arms, guardrails, edge lines, merge points, and underpasses. |
| End module overlaps or falls short | Subtract pivot-to-socket offsets to find remaining span; swap in exact-length modules instead of overlapping into junctions. |
| Broken curbs, dead-end paths, stray grass | Follow road tangents; compensate width at corners and lane flares. Check both sides, inner corners, concave joints, and ramp bases. Never hide gaps with black plates or cover slabs. |
| Vehicles bounce on flat-looking roads | Raycast both collider and visual surface at start, mid, end, both wheel tracks, and seams. Split colliders at grade-change points; test both directions. |
| Z-fighting / mismatched road patches | Find coplanar overlapping areas (including `Terrain`, lawns, hidden faces, foreign copies). Tile edge-to-edge and remove duplicate faces; match Color, Material, `MaterialVariant`, UV scale/offset. Never raise `Y` arbitrarily to hide overlap. |
| Crosswalk / centerline overlap in junctions | Subtract the junction box first; place zebras at sidewalk ends and stop centerlines before zebras. Swap both position and size when changing axes. |

- **Ground & Props**: For rotated parts, project 8 corners or sum `|axis| * halfSize`—AABB only screens suspects; inspect actual wedges, hollow meshes, eaves, trees, and stairs. Raycast real ground at center, corners, and pillar bases (excluding self/temp). On paved plazas, seat planter bases directly on the pavement (`Y` of tile top, not adjacent lawn) so planters never float; keep clear of benches, walls, and doors. Inspect from top, two opposite diagonals, and player eye-level without selection boxes.

## 6. Blender, Export & Viewer

- Follow `radk-blender` rules (`rules/AGENTS.md`): blockout/proportions/anchors/materials before detail; explicit pairwise `radk_allowed_contacts` (no blanket exemptions); keep `< 10,000` tris (`4,000` recommended), `<= 20 MB`, `TEXCOORD_0`, and `Collision` proxy.
- Present reference images and 4-angle contact sheets **separately** (never merge differently sized images). Verify materials and human-scale proportions in Studio **Edit Mode** beside the **2012 Blocky R6 rig (`4 x 5 x 1` studs)**—never launch Playtest just to measure static dimensions.
- On missing `RADK_JSON_START`/`END`, read raw stdout/stderr and test Blender directly with `--python-exit-code 1` (`RADK_BLENDER_BIN`, write permissions). Use `viewer_preview_asset`/`viewer_compare`/`viewer_playtest_report`, or `radk_viewer.web_fallback` on loopback. Never paste raw GLB/base64 into chat. Treat server running, Edit proxy, GLB import, and real Client render as 4 distinct proofs; report `CreateEditableMesh` limits honestly.

## 7. Interactive & Vehicle Testing

- Use controlled Playtest (`--mode playtest`) with real player input (`character_navigation`, `user_keyboard_input`, `user_mouse_input`) for physics, NPCs, camera, animation, UI, state changes, and networking. Never substitute `CFrame` teleports or direct function calls.
- **Curb snagging**: Compare live vehicle against kit; check wheel profile, contact center, ground clearance, raycasts at center AND both tire edges, normals, per-side load, impact speed, and step-assist thresholds in consistent units. Test straight, shallow oblique from both sides, reversing, ramps, landing, garages, sharp turns, and obstacles that must block.
- **Gameplay formulas**: Test both sides, `0`, equality, and values straddling every threshold (`0.25 / 0.5 / 0.75 / 1.0`).

## 8. HUD, Animation & Plugin Warnings

- Follow `rbx-game-ui-ux` and `rbx-animation` rules (`rules/AGENTS.md`). Always inspect `plugins/rbx-game-ui-ux/References/INDEX.md` first for UI themes.
- **Infinite yield on persistent HUDs**: Compare `StarterGui` vs live `PlayerGui`, clone order, `ResetOnSpawn`, and child names/classes. Connect `DescendantAdded` first and run a non-yielding init check; clean old listeners on HUD replacement. Test early join, late join, missing nodes, hold/release, and respawn.
- **Spurious `ContentId` warnings (e.g., `203785492`)**: Search `Source` and asset properties, match actual asset type against caller, and toggle individual plugins on a blank place to isolate account-level plugin noise before touching game audio or disabling Rojo.

## 9. Evidence, Checkpoints & Release Hygiene

- On Studio hang, check window focus, modals, unresponsive plugins, and MCP; retry RADK steps at most twice before switching diagnostics or reporting a block. Use `RADK/core/console_dedup.py --max-lines 50` (Errors/Warns first). Distinguish **measured**, **visually inspected**, **playtested**, and **unverified**.
- On Save requests: verify place and `Edit` mode, save, and report timezone timestamp, `PlaceId`, status (`Saved` + version vs `NotNeeded`), changes, and rollback steps. Save != Publish; never publish unrequested.
- Before release: verify Git root, index, history, diff, ignored files, `unittest`, and `RADK/scripts/security_scan.py`. Manually check EXIF, private data, and reference distribution rights. Never push, change permissions, or expose private evidence unrequested.
- Report concisely in the user's language. When updating this handbook, record **symptom -> verified cause -> fix -> regression check -> scope limit**; keep progress logs and version numbers in separate checkpoints.
