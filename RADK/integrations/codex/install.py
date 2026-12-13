"""Install repository-local Codex discovery without changing user-level config."""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
PLUGINS = ("radk-core", "radk-blender", "radk-viewer")
START = "# RADK managed MCP configuration (start)"
END = "# RADK managed MCP configuration (end)"


def install(root: Path = ROOT) -> int:
    config = root / ".codex" / "config.toml"
    existing = config.read_text(encoding="utf-8") if config.exists() else ""
    if existing.count(START) != existing.count(END) or existing.count(START) > 1:
        raise ValueError("Invalid RADK markers in project Codex config")
    if START in existing:
        before, _, rest = existing.partition(START)
        _, end, after = rest.partition(END)
        if not end or END in before:
            raise ValueError("Invalid RADK marker order in project Codex config")
        existing = (before.rstrip() + "\n\n" + after.lstrip()).strip()

    sections = [START]
    for plugin in PLUGINS[1:]:
        name = plugin + "-mcp"
        if f"mcp_servers.{name}" in existing:
            raise ValueError(f"Project configuration already defines {name}")
        entry = root / "plugins" / plugin / "server" / "mcp_entry.py"
        sections.extend([
            f"[mcp_servers.{name}]",
            f"command = {json.dumps(sys.executable, ensure_ascii=False)}",
            f"args = [{json.dumps(str(entry), ensure_ascii=False)}]",
            f"cwd = {json.dumps(str(root), ensure_ascii=False)}",
            "tool_timeout_sec = 420",
            f"[mcp_servers.{name}.env]",
            f"RADK_ROOT = {json.dumps(str(root), ensure_ascii=False)}",
            "",
        ])
    sections.append(END)

    target = root / ".agents" / "skills"
    skill_sources: list[Path] = [root / "plugins" / plugin for plugin in PLUGINS]
    sibling_plugins = root.parent / "plugins"
    for extra in ("rbx-combat-animation", "rbx-game-ui-ux"):
        extra_dir = sibling_plugins / extra
        if extra_dir.is_dir():
            skill_sources.append(extra_dir)

    seen_skills: set[str] = set()
    count = 0
    for plugin_dir in skill_sources:
        skills_root = plugin_dir / "skills"
        if not skills_root.is_dir():
            continue
        for skill in sorted(skills_root.iterdir()):
            if (skill / "SKILL.md").is_file():
                if skill.name in seen_skills:
                    raise ValueError(f"Duplicate skill name detected: {skill.name}")
                seen_skills.add(skill.name)
                dest = target / skill.name
                if dest.exists():
                    shutil.rmtree(dest)
                shutil.copytree(skill, dest)
                count += 1
    config.parent.mkdir(parents=True, exist_ok=True)
    config.write_text("\n\n".join(filter(None, (existing.strip(), "\n".join(sections)))) + "\n", encoding="utf-8")
    return count


if __name__ == "__main__":
    print(f"Installed {install()} RADK skills and two project MCP servers.")
