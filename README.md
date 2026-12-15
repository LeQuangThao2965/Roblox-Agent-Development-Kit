# Roblox Agent Development Kit (RADK) & Game Plugins

Portable 5-plugin toolkit for AI-assisted Roblox development across **Antigravity**, **Codex**, **Claude Code**, and **OpenCode**:

| Plugin | Purpose |
| :--- | :--- |
| **`radk-core`** | Isolated real-input Roblox Studio playtests, concurrency locks, bounded console logs, and evidence storage. |
| **`radk-blender`** | Headless Blender 5.x `bpy`/`bmesh` modeling, 4-angle QA, auto-fix, GLB/FBX export, and **Edit-Mode 2012 Blocky Avatar scale check**. |
| **`radk-viewer`** | Interactive Three.js GLB viewer, Reference vs 3D / Before vs After comparisons, and playtest reports (MCP App + Web fallback). |
| **`rbx-animation`** | General-purpose Roblox animation pipeline: mocap/sprite-sheet reference-first workflow (in-chat visual preview on image-capable hosts; timing-table fallback on OpenCode), R6/R15 keyframe pacing (`CubicV2`), and `PreSimulation` procedural motion. |
| **`rbx-game-ui-ux`** | `1920x1080` + `UIScale` HUDs, `PreferredInput` prompts, child-`UIScale` tactile motion, ghost-damage bars, `CanvasGroup` modals, and **7-theme local `References/` library**. |

---

## Ask Your AI Agent to Install Automatically

After cloning this repo, open the folder in **Antigravity**, **Codex**, **Claude Code**, or **OpenCode** and paste:

> Check Python 3.11+ and Blender 5.x+, install `RADK\requirements.txt` (`mcp>=1.20.0,<2`), and populate the 35 UI reference images (`plugins\rbx-game-ui-ux\scripts\build_ui_references.py --skip-existing`). Then install these as **native plugins/skills + live MCP servers for the exact AI app you are running in** (Antigravity: `.\scripts\install_all.ps1`; Codex: `package_plugin.py` + `codex plugin marketplace add` + `codex plugin add` for `radk`, `rbx-animation`, `rbx-game-ui-ux`; Claude Code: `package_claude_marketplace.py` + `claude plugin marketplace add` + `claude plugin install`; OpenCode: `install_opencode.py --scope global`), avoid duplicate installs, and verify that both skills and MCP servers are active.

---

## App-Specific Native Setup

### 1. Antigravity (5 Native Plugins + MCP)
**Double-click** `setup.bat` in the repo root, **or** run in PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install_all.ps1
```

Installs all 5 native Antigravity plugins into `%USERPROFILE%\.gemini\config\plugins\`, populates the 35 UI reference PNGs, verifies `mcp>=1.20.0,<2` without duplicate installs, and runs `doctor`.
*(Optional flags: `-Suite radk`, `-Suite extras`, `-SkipPip`, `-SkipCodex`.)*

### 2. OpenAI Codex (3 Native Plugins in Settings -> Plugins + 14 Skills + 2 MCPs)
First ensure Python 3.11+ and `RADK\requirements.txt` are installed (or run `.\scripts\install_all.ps1 -SkipCodex`), then build the local Codex marketplace and install all 3 plugins:

```powershell
python .\RADK\integrations\codex\package_plugin.py
codex plugin marketplace add .\RADK\integrations\codex\.local-marketplace
codex plugin add radk@radk-local
codex plugin add rbx-animation@radk-local
codex plugin add rbx-game-ui-ux@radk-local
```

Reopen Codex if the **Settings -> Plugins** tab still shows the previous catalog.
*(Fallback for project-only skills/MCP without the Plugins tab: `python .\RADK\integrations\codex\install.py`.)*

### 3. Claude Code (3 Native Plugins + 14 Skills + 6 Agents + 2 MCPs)
Build the local Claude Code marketplace and install all 3 plugins:

```powershell
python .\scripts\package_claude_marketplace.py
claude plugin marketplace add ./integrations/claude/.local-marketplace
claude plugin install radk@radk-local
claude plugin install rbx-animation@radk-local
claude plugin install rbx-game-ui-ux@radk-local
```

### 4. OpenCode (14 Native Skills + 2 Local MCPs)
Merge `radk-blender-mcp` and `radk-viewer-mcp` into `opencode.json` and install all 14 skills (plus `References/`):

```powershell
python .\scripts\install_opencode.py --scope global
opencode mcp list
```

Use `--scope project --target-dir <your-project>` for per-project setup, and launch the local Web Viewer fallback when needed:
```powershell
$env:PYTHONPATH = Join-Path $PWD "RADK\packages"
python -m radk_viewer.web_fallback --port 18765
```

---

## Requirements

- **OS**: Windows (PowerShell 5.1+)
- **Python**: `3.11+` and **Git**
- **Blender**: **5.x+ recommended (`5.1.x` / `5.2.x+`)** — mature, full-featured, with improved agent workflow support.
  *(If Blender is outside default paths or `PATH`, set `RADK_BLENDER_BIN` to `blender.exe`.)*
- **Roblox Studio**: Installed with **Roblox Studio MCP** enabled (required for live playtests).
- **Node.js / npm** *(optional)*: Only needed if rebuilding the Viewer UI (`RADK/packages/radk_viewer/ui/dist/app.html` is prebuilt).

---

## Python Dependencies

Install all at once from the repo root:

```powershell
pip install -r RADK\requirements.txt
```

Individual packages:
- **`mcp>=1.20.0,<2`** — `pip install "mcp>=1.20.0,<2"`
- **`pillow>=10.0.0`** — `pip install "pillow>=10.0.0"`
- **`pydantic>=2.0.0`** — `pip install "pydantic>=2.0.0"`
- **`numpy>=1.26.0`** — `pip install "numpy>=1.26.0"`

---

## Verify, Repair & Troubleshoot

- **Health check**: `powershell -ExecutionPolicy Bypass -File .\RADK\scripts\doctor.ps1 -Plugin all`
- **Unit & portability tests**: `python -m unittest discover -s .\RADK\tests -p "test_phase*.py" -v`
- **Moved folder or switched accounts?** `powershell -ExecutionPolicy Bypass -File .\RADK\scripts\repair.ps1`

---

## License

- RADK is licensed under the [MIT License](RADK/LICENSE).
- Bundled Viewer UI dependencies are listed in [THIRD_PARTY_NOTICES.txt](RADK/packages/radk_viewer/ui/THIRD_PARTY_NOTICES.txt).
