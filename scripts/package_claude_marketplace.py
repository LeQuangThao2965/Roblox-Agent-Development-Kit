"""Build a native Claude Code local plugin marketplace for RADK and Roblox Game Plugins."""

from __future__ import annotations

import json
import shutil
import sys
import tomllib
from pathlib import Path

WORKSPACE_ROOT = Path(__file__).resolve().parents[1]
RADK_ROOT = WORKSPACE_ROOT / "RADK"
MARKETPLACE = WORKSPACE_ROOT / "integrations" / "claude" / ".local-marketplace"
RADK_PLUGINS = ("radk-core", "radk-blender", "radk-viewer")


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def _copy_clean_dir(src: Path, dst: Path) -> None:
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)


def main() -> None:
    project = tomllib.loads((RADK_ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    radk_pkg = MARKETPLACE / "plugins" / "radk"
    radk_skills = radk_pkg / "skills"
    radk_agents = radk_pkg / "agents"
    radk_agents.mkdir(parents=True, exist_ok=True)

    mcp_servers: dict[str, dict] = {}
    for plugin in RADK_PLUGINS:
        source = RADK_ROOT / "plugins" / plugin
        for skill in sorted((source / "skills").glob("*/SKILL.md")):
            _copy_clean_dir(skill.parent, radk_skills / skill.parent.name)
        for agent_md in sorted((source / "agents").glob("*.md")):
            shutil.copy2(agent_md, radk_agents / agent_md.name)
        entry = source / "server" / "mcp_entry.py"
        if entry.is_file():
            mcp_servers[plugin] = {
                "command": sys.executable,
                "args": [str(entry)],
                "env": {"RADK_ROOT": str(RADK_ROOT)},
            }

    write_json(radk_pkg / ".claude-plugin" / "plugin.json", {
        "name": "radk",
        "version": project["version"],
        "description": "Roblox Studio playtest workflows, Blender 5.x asset pipeline, and Three.js evidence viewer.",
    })
    write_json(radk_pkg / ".mcp.json", {"mcpServers": mcp_servers})

    marketplace_plugins = [{
        "name": "radk",
        "source": "./plugins/radk",
        "description": "Roblox Studio playtest workflows, Blender 5.x asset pipeline, and Three.js evidence viewer.",
    }]

    extras = (
        ("rbx-combat-animation", "Battlegrounds keyframe pacing, R6/R15 smear offsets, directional dash springs, hitstop, and camera juice."),
        ("rbx-game-ui-ux", "Responsive 1920x1080 ScreenGui HUDs, child-UIScale tactile feedback, and 7-theme visual reference library."),
    )
    for extra_name, desc in extras:
        extra_src = WORKSPACE_ROOT / "plugins" / extra_name
        if not extra_src.is_dir():
            continue
        extra_pkg = MARKETPLACE / "plugins" / extra_name
        for skill in sorted((extra_src / "skills").glob("*/SKILL.md")):
            _copy_clean_dir(skill.parent, extra_pkg / "skills" / skill.parent.name)
        refs_src = extra_src / "References"
        if refs_src.is_dir():
            _copy_clean_dir(refs_src, extra_pkg / "References")
        write_json(extra_pkg / ".claude-plugin" / "plugin.json", {
            "name": extra_name,
            "version": project["version"],
            "description": desc,
        })
        marketplace_plugins.append({
            "name": extra_name,
            "source": f"./plugins/{extra_name}",
            "description": desc,
        })

    write_json(MARKETPLACE / ".claude-plugin" / "marketplace.json", {
        "name": "radk-local",
        "owner": {"name": "RADK Contributors"},
        "plugins": marketplace_plugins,
    })
    print(MARKETPLACE)


if __name__ == "__main__":
    main()
