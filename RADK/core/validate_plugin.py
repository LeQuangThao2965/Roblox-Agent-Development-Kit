"""Strict Antigravity plugin validator for RADK (compensates for unavailable agy CLI)."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

ALLOWED_PLUGIN_KEYS = {
    "name",
    "displayName",
    "description",
    "version",
    "author",
    "homepage",
    "repository",
    "logo",
    "suggestedPrompts",
    "disabled",
}
ALLOWED_HOOK_EVENTS = {
    "SessionStart",
    "PreToolUse",
    "PostToolUse",
    "PreInvocation",
    "PostInvocation",
    "Stop",
}
ALLOWED_AGENT_MODELS = {"inherit", "flash", "pro"}
KNOWN_TOOLS = {
    "read_file",
    "write_file",
    "edit_file",
    "run_command",
    "list_resources",
    "read_resource",
    "search_web",
    "invoke_subagent",
    "define_subagent",
    "send_message",
    "manage_subagents",
    "manage_task",
    "schedule",
    "ask_question",
    "update_focus",
    "update_steps",
}


def strip_jsonc(text: str) -> str:
    text = re.sub(r"//.*?$", "", text, flags=re.MULTILINE)
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)
    text = re.sub(r",(\s*[}\]])", r"\1", text)
    return text


def parse_frontmatter(text: str) -> dict[str, Any] | None:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return None
    data: dict[str, Any] = {}
    for line in lines[1:end_idx]:
        if ":" in line and not line.lstrip().startswith("-"):
            key, val = line.split(":", 1)
            data[key.strip()] = val.strip().strip('"').strip("'")
    return data


def validate_plugin(plugin_dir: Path) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []

    manifest_path = plugin_dir / "plugin.json"
    if not manifest_path.exists():
        errors.append("Missing plugin.json")
        return {"ok": False, "errors": errors, "warnings": warnings}

    try:
        manifest = json.loads(strip_jsonc(manifest_path.read_text(encoding="utf-8")))
    except json.JSONDecodeError as exc:
        errors.append(f"Invalid plugin.json: {exc}")
        return {"ok": False, "errors": errors, "warnings": warnings}

    unknown_keys = set(manifest.keys()) - ALLOWED_PLUGIN_KEYS
    if unknown_keys:
        errors.append(f"Unsupported plugin.json top-level keys: {sorted(unknown_keys)}")

    name = manifest.get("name", "")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", str(name)):
        errors.append(f"plugin.json 'name' must be lowercase kebab-case, got: {name!r}")

    logo = manifest.get("logo")
    if logo and not (plugin_dir / logo).exists():
        errors.append(f"plugin.json logo file missing: {logo}")

    prompts = manifest.get("suggestedPrompts", [])
    if isinstance(prompts, list) and len(prompts) > 3:
        errors.append(f"suggestedPrompts has {len(prompts)} items (max 3)")

    hooks_path = plugin_dir / "hooks.json"
    if hooks_path.exists():
        try:
            hooks_data = json.loads(hooks_path.read_text(encoding="utf-8"))
            for hook_name, spec in hooks_data.items():
                if not isinstance(spec, dict):
                    errors.append(f"Hook {hook_name} must be an object")
                    continue
                for key, val in spec.items():
                    if key == "enabled":
                        continue
                    if key not in ALLOWED_HOOK_EVENTS:
                        errors.append(f"Hook {hook_name} has invalid event {key}")
                        continue
                    if key in ("PreToolUse", "PostToolUse"):
                        for grp in val:
                            if "matcher" not in grp or "hooks" not in grp:
                                errors.append(f"Hook {hook_name}.{key} missing matcher/hooks")
                            for h in grp.get("hooks", []):
                                if h.get("type", "command") != "command":
                                    errors.append(f"Hook {hook_name}.{key} only supports type='command'")
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid hooks.json: {exc}")

    rules_path = plugin_dir / "rules" / "AGENTS.md"
    if rules_path.exists():
        rules_text = rules_path.read_text(encoding="utf-8")
        if rules_text.lstrip().startswith("---"):
            errors.append("rules/AGENTS.md must be plain markdown with NO YAML frontmatter")

    for skill_md in sorted((plugin_dir / "skills").glob("*/SKILL.md")) if (plugin_dir / "skills").exists() else []:
        fm = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
        if not fm or not fm.get("name") or not fm.get("description"):
            errors.append(f"{skill_md.relative_to(plugin_dir)} missing required name/description frontmatter")

    for agent_md in sorted((plugin_dir / "agents").glob("*.md")) if (plugin_dir / "agents").exists() else []:
        fm = parse_frontmatter(agent_md.read_text(encoding="utf-8"))
        if not fm or not fm.get("name") or not fm.get("description"):
            errors.append(f"{agent_md.relative_to(plugin_dir)} missing required name/description frontmatter")
            continue
        model = fm.get("model", "inherit")
        if model not in ALLOWED_AGENT_MODELS:
            errors.append(f"{agent_md.name} invalid model {model!r}; allowed: {sorted(ALLOWED_AGENT_MODELS)}")
        if "tools" in fm:
            raw_tools = [t.strip() for t in fm["tools"].strip("[]").split(",") if t.strip()]
            bad = [t for t in raw_tools if t not in KNOWN_TOOLS]
            if bad:
                errors.append(f"{agent_md.name} has unknown tools: {bad}")

    for file_path in plugin_dir.rglob("*"):
        if file_path.is_file() and file_path.suffix in {".md", ".json", ".py", ".ps1", ".lua"}:
            content = file_path.read_text(encoding="utf-8", errors="ignore").lower()
            if "ropilot" in content:
                errors.append(f"Forbidden 'ropilot' reference in {file_path.relative_to(plugin_dir)}")

    return {"ok": len(errors) == 0, "plugin": str(plugin_dir), "errors": errors, "warnings": warnings}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate an Antigravity RADK plugin")
    parser.add_argument("plugin_dir", type=Path)
    args = parser.parse_args(argv)
    res = validate_plugin(args.plugin_dir)
    print(json.dumps(res, indent=2))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
