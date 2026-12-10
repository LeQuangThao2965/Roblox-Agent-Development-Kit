"""Portable entrypoint for radk-blender-mcp Stdio server."""

from __future__ import annotations

import os
import sys
from pathlib import Path


def _resolve_packages_dir() -> Path:
    env_root = os.environ.get("RADK_ROOT")
    if env_root:
        p = Path(env_root) / "packages"
        if p.exists():
            return p
    plugin_root = Path(__file__).resolve().parent.parent
    radk_root_file = plugin_root / ".radk_root"
    if radk_root_file.exists():
        p = Path(radk_root_file.read_text(encoding="utf-8").strip()) / "packages"
        if p.exists():
            return p
    return Path(__file__).resolve().parents[3] / "packages"


PACKAGES_DIR = _resolve_packages_dir()
if str(PACKAGES_DIR) not in sys.path:
    sys.path.insert(0, str(PACKAGES_DIR))

from radk_blender.mcp_server import main  # noqa: E402

if __name__ == "__main__":
    main()
