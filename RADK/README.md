# RADK — Roblox Agent Development Kit

RADK combines isolated Roblox Studio playtests, a headless Blender asset pipeline, and an interactive viewer for generated assets and runtime evidence.

| Module | Shared implementation |
| --- | --- |
| `radk-core` | Studio locks, a Luau playtest harness, bounded console reports and evidence storage in `core/`. |
| `radk-blender` | Procedural presets, four-view rendering, geometry repair, GLB/FBX export and technical checks in `packages/radk_blender/`. |
| `radk-viewer` | Three.js model previews, visual comparisons and playtest reports in `packages/radk_viewer/`. |

**Requirements.** Python 3.11+ and Git. Install Blender 5.x for asset generation and Roblox Studio with its MCP connection for live playtests. Set `RADK_BLENDER_BIN` if Blender is outside the default installation paths and `PATH`. Use Node.js and npm if you rebuild the bundled Viewer. The Windows installer and live Studio path are the tested installation targets.

## Install in Codex

To install RADK as a desktop plugin, run these commands from the RADK directory after creating the virtual environment and installing `requirements.txt`.

```powershell
.\.venv\Scripts\python.exe integrations\codex\package_plugin.py
codex plugin marketplace add ./integrations/codex/.local-marketplace
codex plugin add radk@radk-local
```

Reopen the desktop app if the Plugins tab still shows the previous catalog. The native plugin bundles the RADK skills and launches both MCP servers from this checkout. Keep the checkout and its virtual environment available on this machine.

### Project-local setup

From the repository root, run the following in PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe integrations\codex\install.py
```

Open the repository root as a trusted Codex project and start a new chat to load the project config. The installer copies the canonical skills into `.agents/skills/` and registers the Blender and Viewer servers in `.codex/config.toml`. It uses the Python interpreter that ran the installer. Configure Roblox Studio MCP using your existing Studio setup. After moving or renaming the checkout, recreate the virtual environment at the destination and rerun the installer so Codex receives the new paths. See the [Codex skill guide](https://learn.chatgpt.com/docs/build-skills) and [MCP setup](https://learn.chatgpt.com/docs/extend/mcp?surface=cli).

## Install in Antigravity

Make the selected Python environment available as `python` on `PATH`, install `requirements.txt`, then run:

```powershell
.\scripts\install.ps1 -Plugin all
.\scripts\doctor.ps1 -Plugin all
```

The installer defaults to the Antigravity user plugin directory. Use `-PluginsRoot` with both commands to validate an isolated install directory. Rerun install after moving the checkout so the plugin markers point to its new location. Antigravity uses its native plugin manifests, lock hook, agent routing, and optional language-server discovery.

## Run and review

```powershell
$env:PYTHONPATH = Join-Path $PWD packages
python -m radk_blender.pipeline --preset stylized_street_lamp --out-dir evidence/demo/lamp --reference references_local/lamp.png
python -m radk_viewer.web_fallback --port 18765
```

Use a local reference you have permission to use, or omit `--reference`. The image becomes evidence for artistic review. Model selection and design changes are performed by the agent or artist. The Blender CLI builds a named preset. Procedural RADK materials export their base PBR factors. Detailed procedural maps require baking before texture fidelity can be assessed.

Open [the local Web Viewer](http://127.0.0.1:18765/) to inspect GLB geometry, compare references and renders, or select a playtest report. With an MCP App host, use `viewer_preview_asset`, `viewer_compare`, and `viewer_playtest_report`. For gameplay, open the bundled `test-places/radk_playtest_sandbox.rbxlx`, verify the local place identity and acquire the shared Studio lock before testing with keyboard or mouse input. Follow the `radk-playtest` skill to record runtime assertions and return to Edit mode.

## Verify and package

```powershell
python -m unittest discover -s tests -v
python scripts/security_scan.py
.\scripts\backup.ps1
```

The scanner reports matching files without printing matched values and checks release candidates, staged content and reachable Git history. It can use a local private-terms file for project-specific identifiers. The backup requires a Git checkout and selects source entries using Git's ignore rules. Review distribution rights and screenshot contents before sharing any local evidence. Rebuild the Viewer with `npm ci` and `npm run build` from `packages/radk_viewer/ui/`.

RADK is offered under the [MIT License](LICENSE). The bundled Viewer dependencies have their own [third-party notices](packages/radk_viewer/ui/THIRD_PARTY_NOTICES.txt).
