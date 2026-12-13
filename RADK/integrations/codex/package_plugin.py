"""Build a local Codex marketplace using this checkout and Python environment."""

import json
import shutil
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MARKETPLACE = ROOT / "integrations" / "codex" / ".local-marketplace"
PLUGINS = ("radk-core", "radk-blender", "radk-viewer")


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def _copy_clean_dir(src: Path, dst: Path) -> None:
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)


def main() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    package = MARKETPLACE / "plugins" / "radk"
    skills = package / "skills"
    servers = {}
    for plugin in PLUGINS:
        source = ROOT / "plugins" / plugin
        for skill in sorted((source / "skills").glob("*/SKILL.md")):
            _copy_clean_dir(skill.parent, skills / skill.parent.name)
        entry = source / "server" / "mcp_entry.py"
        if entry.is_file():
            servers[plugin.replace("-", "_")] = {
                "command": sys.executable,
                "args": [str(entry)],
                "cwd": str(ROOT),
                "env": {"RADK_ROOT": str(ROOT)},
                "tool_timeout_sec": 420,
            }

    write_json(package / ".codex-plugin" / "plugin.json", {
        "name": "radk",
        "version": project["version"],
        "description": "Roblox Studio playtest workflows, Blender asset tools, and an evidence viewer.",
        "skills": "./skills/",
        "mcpServers": "./.mcp.json",
        "interface": {"displayName": "RADK"},
    })
    write_json(package / ".mcp.json", {"mcpServers": servers})

    marketplace_plugins = [{
        "name": "radk",
        "source": {"source": "local", "path": "./plugins/radk"},
        "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
        "category": "Development",
    }]

    sibling_plugins = ROOT.parent / "plugins"
    extras = (
        ("rbx-combat-animation", "Roblox Combat & Procedural Animation", "Battlegrounds keyframe pacing, R6/R15 smear offsets, directional dash springs, hitstop, and camera juice."),
        ("rbx-game-ui-ux", "Roblox Game UI & UX", "Responsive 1920x1080 ScreenGui HUDs, child-UIScale tactile feedback, and 7-theme visual reference library."),
    )
    for extra_name, display_name, desc in extras:
        extra_src = sibling_plugins / extra_name
        if not extra_src.is_dir():
            continue
        extra_pkg = MARKETPLACE / "plugins" / extra_name
        for skill in sorted((extra_src / "skills").glob("*/SKILL.md")):
            _copy_clean_dir(skill.parent, extra_pkg / "skills" / skill.parent.name)
        refs_src = extra_src / "References"
        if refs_src.is_dir():
            _copy_clean_dir(refs_src, extra_pkg / "References")
        write_json(extra_pkg / ".codex-plugin" / "plugin.json", {
            "name": extra_name,
            "version": project["version"],
            "description": desc,
            "skills": "./skills/",
            "interface": {"displayName": display_name},
        })
        marketplace_plugins.append({
            "name": extra_name,
            "source": {"source": "local", "path": f"./plugins/{extra_name}"},
            "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
            "category": "Development",
        })

    write_json(MARKETPLACE / ".agents" / "plugins" / "marketplace.json", {
        "name": "radk-local",
        "interface": {"displayName": "RADK Local"},
        "plugins": marketplace_plugins,
    })
    print(MARKETPLACE)


if __name__ == "__main__":
    main()
