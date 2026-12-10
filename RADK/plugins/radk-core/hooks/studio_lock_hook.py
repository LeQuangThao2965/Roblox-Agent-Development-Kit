"""Antigravity lifecycle hook for per-studio_id concurrency locking."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path


def _resolve_core_dir() -> Path:
    env_root = os.environ.get("RADK_ROOT")
    if env_root:
        p = Path(env_root) / "core"
        if p.exists():
            return p
    plugin_root = Path(__file__).resolve().parent.parent
    radk_root_file = plugin_root / ".radk_root"
    if radk_root_file.exists():
        p = Path(radk_root_file.read_text(encoding="utf-8").strip()) / "core"
        if p.exists():
            return p
    return Path(__file__).resolve().parents[3] / "core"


CORE_DIR = _resolve_core_dir()
if str(CORE_DIR) not in sys.path:
    sys.path.insert(0, str(CORE_DIR))

import studio_lock  # noqa: E402

MUTATING_TOOLS = {
    "start_stop_play",
    "execute_luau",
    "user_keyboard_input",
    "user_mouse_input",
    "character_navigation",
    "multi_edit",
    "save_place",
    "insert_asset",
    "video_capture",
}


def handle_payload(payload: dict, locks_dir: Path = studio_lock.DEFAULT_LOCKS_DIR) -> dict:
    event = payload.get("hookEventName", "")
    owner = payload.get("conversationId") or "unknown-owner"

    if event == "Stop":
        studio_lock.release_owner(locks_dir, owner)
        return {"decision": "allow"}

    tool_call = payload.get("toolCall") or {}
    args = tool_call.get("args") or {}
    server_name = args.get("ServerName") or args.get("serverName") or ""
    tool_name = args.get("ToolName") or args.get("toolName") or ""
    tool_args = args.get("Arguments") or args.get("arguments") or {}

    if server_name != "Roblox_Studio" or tool_name not in MUTATING_TOOLS:
        return {"decision": "allow"} if event == "PreToolUse" else {}

    studio_id = tool_args.get("studio_id")
    if not studio_id:
        return {"decision": "allow"} if event == "PreToolUse" else {}

    if event == "PreToolUse":
        mode = "playtest" if (tool_name == "start_stop_play" and tool_args.get("is_start") is True) else "call"
        res = studio_lock.acquire_lock(
            locks_dir=locks_dir,
            studio_id=studio_id,
            owner=owner,
            mode=mode,
            ttl=180.0 if mode == "playtest" else 60.0,
            timeout=0.0,
            tool_name=tool_name,
            pid=0,
        )
        if res.get("ok"):
            return {"decision": "allow"}
        holder = res.get("holder") or {}
        return {
            "decision": "deny",
            "reason": f"Studio '{studio_id}' is locked by '{holder.get('owner')}' (mode={holder.get('mode')}, tool={holder.get('tool_name')}).",
        }

    if event == "PostToolUse":
        if tool_name == "start_stop_play" and tool_args.get("is_start") is False:
            studio_lock.release_lock(locks_dir, studio_id, owner)
        elif tool_name != "start_stop_play":
            status = studio_lock.status_locks(locks_dir, studio_id)
            locks = status.get("locks") or []
            if locks and locks[0].get("owner") == owner and locks[0].get("mode") == "call":
                studio_lock.release_lock(locks_dir, studio_id, owner)
        return {}

    return {}


def main() -> int:
    raw = sys.stdin.read().strip()
    if not raw:
        print(json.dumps({"decision": "allow"}))
        return 0
    payload = json.loads(raw)
    out = handle_payload(payload)
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
