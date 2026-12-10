# RADK — Roblox Agent Development Kit

Portable 3-plugin toolkit for AI-assisted Roblox development:
- **`radk-core`**: Isolated real-input Roblox Studio playtests, Studio concurrency locks, bounded console logs, and evidence storage.
- **`radk-blender`**: Headless Blender `bpy`/`bmesh` stylized 3D modeling, 4-angle EEVEE rendering, auto-repair QA, and GLB/FBX export.
- **`radk-viewer`**: Interactive Three.js GLB viewer, Reference vs 3D / Before vs After comparisons, and playtest reports (MCP App + local Web Viewer fallback).

Repository layout:
- `.agents/AGENTS.md` — Workspace discovery rules.
- `RADK/` — Core engines, plugins, Python packages, tests, and lifecycle scripts (see [RADK/README.md](RADK/README.md) for deep technical details).

---

## Requirements

- **OS**: Windows (PowerShell 5.1+)
- **Python**: `3.11+` and **Git**
- **Blender**: **5.x+ recommended (`5.1.x` / `5.2.x+`)** — mature, full-featured, with improved agent workflow support.
  *(If Blender is installed outside default paths or `PATH`, set `RADK_BLENDER_BIN` to `blender.exe`.)*
- **Roblox Studio**: Installed with **Roblox Studio MCP** enabled (required for live playtests).
- **Node.js / npm** *(optional)*: Only needed if rebuilding the Viewer UI (`RADK/packages/radk_viewer/ui/dist/app.html` is already prebuilt).

---

## Python Dependencies

Install all at once from the repo root:

```powershell
pip install -r RADK\requirements.txt
```

Or install each required package individually:

- **`mcp>=1.20.0`** (MCP server & stdio transport)
  ```powershell
  pip install "mcp>=1.20.0"
  ```
- **`pillow>=10.0.0`** (Contact sheets & image processing)
  ```powershell
  pip install "pillow>=10.0.0"
  ```
- **`pydantic>=2.0.0`** (Schema & config validation)
  ```powershell
  pip install "pydantic>=2.0.0"
  ```
- **`numpy>=1.26.0`** (Geometry & mesh calculations)
  ```powershell
  pip install "numpy>=1.26.0"
  ```

---

## Quick Install

### Antigravity
Run once from the repository root (copies plugins into `%USERPROFILE%\.gemini\config\plugins\` so they work across all your Roblox projects):

```powershell
powershell -ExecutionPolicy Bypass -File .\RADK\scripts\install.ps1 -Plugin all
```

### Codex
Run from the repository root, then open `RADK/` as a **trusted project** in a new Codex chat:

```powershell
python .\RADK\integrations\codex\install.py
```

---

## Verify & Troubleshoot

- **Health check** (Python, deps, Blender CLI, installed plugins, locks):
  ```powershell
  powershell -ExecutionPolicy Bypass -File .\RADK\scripts\doctor.ps1 -Plugin all
  ```
- **Run unit & portability tests**:
  ```powershell
  python -m unittest discover -s .\RADK\tests -p "test_phase*.py" -v
  ```
- **Moved folder or switched accounts?** Repair locks, plugins, and MCP paths:
  ```powershell
  powershell -ExecutionPolicy Bypass -File .\RADK\scripts\repair.ps1
  ```
- **Local Web Viewer fallback** (if MCP App UI is unavailable):
  ```powershell
  $env:PYTHONPATH = Join-Path $PWD "RADK\packages"
  python -m radk_viewer.web_fallback --port 18765
  ```

---

## Ask Your AI Agent to Install Automatically

After cloning this repo, open the folder in Antigravity or Codex and paste:

> Check Python 3.11+ and Blender 5.x+, install `RADK\requirements.txt`, run `RADK\scripts\install.ps1 -Plugin all` (and `RADK\integrations\codex\install.py` if using Codex), then run `RADK\scripts\doctor.ps1 -Plugin all` and confirm everything is ready.

---

## License

- RADK is licensed under the [MIT License](RADK/LICENSE).
- Bundled Viewer UI dependencies are listed in [THIRD_PARTY_NOTICES.txt](RADK/packages/radk_viewer/ui/THIRD_PARTY_NOTICES.txt).
