# Roblox Agent Development Kit (RADK) & Game Plugins

Portable 5-plugin toolkit for AI-assisted Roblox development across **Antigravity**, **Codex**, and **OpenCode**:

| Plugin | Purpose |
| :--- | :--- |
| **`radk-core`** | Isolated real-input Roblox Studio playtests, concurrency locks, bounded console logs, and evidence storage. |
| **`radk-blender`** | Headless Blender 5.x `bpy`/`bmesh` modeling, 4-angle QA, auto-fix, GLB/FBX export, and **Edit-Mode 2012 Blocky Avatar scale check**. |
| **`radk-viewer`** | Interactive Three.js GLB viewer, Reference vs 3D / Before vs After comparisons, and playtest reports (MCP App + Web fallback). |
| **`rbx-combat-animation`** | Battlegrounds 4-phase keyframe pacing (`CubicV2`), R6 smear offsets / R15 whip-chains, `PreSimulation` `joint.Transform` springs, hitstop, and FOV juice. |
| **`rbx-game-ui-ux`** | `1920x1080` + `UIScale` HUDs, `PreferredInput` prompts, child-`UIScale` tactile motion, ghost-damage bars, `CanvasGroup` modals, and **7-theme local `References/` library**. |

---

## Ask Your AI Agent to Install Automatically

After cloning this repo, open the folder in **Antigravity** or **Codex** and paste:

> Check Python 3.11+ and Blender 5.x+, then run `powershell -ExecutionPolicy Bypass -File .\scripts\install_all.ps1` (which checks/installs `RADK\requirements.txt`, builds the 35 UI reference images, installs all 5 Antigravity plugins + 13 Codex skills without duplicates, and runs `doctor`). Confirm everything passes.

---

## One-Command / Double-Click Setup

- **Double-click** `setup.bat` in the repo root, **or** run in PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install_all.ps1
```

`install_all.ps1` is idempotent and version-safe: it skips `pip` packages already installed at compatible versions, cleans stale files, prevents duplicate plugin/skill entries, populates `plugins/rbx-game-ui-ux/References/` (7 themes, 35 PNGs), and runs `doctor`.

Optional flags:
- `-Suite radk` (install only the 3 RADK plugins) or `-Suite extras` (only `rbx-combat-animation` + `rbx-game-ui-ux`)
- `-SkipPip` / `-SkipCodex`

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

Installed automatically by `setup.bat` / `install_all.ps1`, or manually via:

```powershell
pip install -r RADK\requirements.txt
```

Individual packages:
- **`mcp>=1.20.0`** — `pip install "mcp>=1.20.0"`
- **`pillow>=10.0.0`** — `pip install "pillow>=10.0.0"`
- **`pydantic>=2.0.0`** — `pip install "pydantic>=2.0.0"`
- **`numpy>=1.26.0`** — `pip install "numpy>=1.26.0"`

---

## Verify, Repair & Troubleshoot

- **Health check**: `powershell -ExecutionPolicy Bypass -File .\RADK\scripts\doctor.ps1 -Plugin all`
- **Unit & portability tests**: `python -m unittest discover -s .\RADK\tests -p "test_phase*.py" -v`
- **Moved folder or switched accounts?** `powershell -ExecutionPolicy Bypass -File .\RADK\scripts\repair.ps1`
- **Local Web Viewer fallback**:
  ```powershell
  $env:PYTHONPATH = Join-Path $PWD "RADK\packages"
  python -m radk_viewer.web_fallback --port 18765
  ```

---

## License

- RADK is licensed under the [MIT License](RADK/LICENSE).
- Bundled Viewer UI dependencies are listed in [THIRD_PARTY_NOTICES.txt](RADK/packages/radk_viewer/ui/THIRD_PARTY_NOTICES.txt).
