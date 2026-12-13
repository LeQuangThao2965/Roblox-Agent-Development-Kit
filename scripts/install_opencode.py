"""Install RADK + Roblox Game Plugins (13 skills + 2 local MCP servers) into OpenCode."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

WORKSPACE_ROOT = Path(__file__).resolve().parents[1]
RADK_ROOT = WORKSPACE_ROOT / "RADK"


def _copy_clean_dir(src: Path, dst: Path) -> None:
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)


def install_opencode(scope: str = "global", target_dir: Path | None = None, dry_run: bool = False) -> dict:
    if scope == "project":
        base = (target_dir or Path.cwd()).resolve()
        config_path = base / "opencode.json"
        skills_dir = base / ".opencode" / "skills"
    else:
        base = Path.home() / ".config" / "opencode"
        config_path = base / "opencode.json"
        skills_dir = base / "skills"

    existing: dict = {}
    if config_path.is_file():
        existing = json.loads(config_path.read_text(encoding="utf-8"))

    existing.setdefault("$schema", "https://opencode.ai/config.json")
    mcp = existing.setdefault("mcp", {})
    packages_dir = str(RADK_ROOT / "packages")
    mcp["radk-blender-mcp"] = {
        "type": "local",
        "command": [sys.executable, "-m", "radk_blender.mcp_server"],
        "environment": {"PYTHONPATH": packages_dir, "RADK_ROOT": str(RADK_ROOT)},
        "enabled": True,
    }
    mcp["radk-viewer-mcp"] = {
        "type": "local",
        "command": [sys.executable, "-m", "radk_viewer.mcp_server"],
        "environment": {"PYTHONPATH": packages_dir, "RADK_ROOT": str(RADK_ROOT)},
        "enabled": True,
    }

    skill_sources = [
        RADK_ROOT / "plugins" / "radk-core",
        RADK_ROOT / "plugins" / "radk-blender",
        RADK_ROOT / "plugins" / "radk-viewer",
        WORKSPACE_ROOT / "plugins" / "rbx-combat-animation",
        WORKSPACE_ROOT / "plugins" / "rbx-game-ui-ux",
    ]

    copied_skills: list[str] = []
    if not dry_run:
        config_path.parent.mkdir(parents=True, exist_ok=True)
        config_path.write_text(json.dumps(existing, indent=2) + "\n", encoding="utf-8")
        skills_dir.mkdir(parents=True, exist_ok=True)
        for pdir in skill_sources:
            for skill_md in sorted((pdir / "skills").glob("*/SKILL.md")):
                dest = skills_dir / skill_md.parent.name
                _copy_clean_dir(skill_md.parent, dest)
                copied_skills.append(skill_md.parent.name)
            refs_src = pdir / "References"
            if refs_src.is_dir() and (skills_dir / "rbx-hud-layout-systems").is_dir():
                _copy_clean_dir(refs_src, skills_dir / "rbx-hud-layout-systems" / "References")
    else:
        for pdir in skill_sources:
            for skill_md in sorted((pdir / "skills").glob("*/SKILL.md")):
                copied_skills.append(skill_md.parent.name)

    return {
        "ok": True,
        "scope": scope,
        "config_path": str(config_path),
        "skills_dir": str(skills_dir),
        "skills_count": len(copied_skills),
        "mcp_servers": ["radk-blender-mcp", "radk-viewer-mcp"],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Install RADK and Roblox plugins into OpenCode")
    parser.add_argument("--scope", choices=("global", "project"), default="global")
    parser.add_argument("--target-dir", type=Path, help="Project directory when --scope project")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    res = install_opencode(scope=args.scope, target_dir=args.target_dir, dry_run=args.dry_run)
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
