---
name: radk-studio-ops
description: Multi-studio discovery, place verification, concurrency lock recovery, and routing to built-in Roblox_Studio skills.
---

# RADK Studio Operations

1. **Studio Discovery**:
   - Call `list_roblox_studios` and `get_studio_state(studio_id=<id>)`.
   - Verify target place identity before any edit or playtest.
2. **Lock Management**:
   - Check locks: `python <RADK_ROOT>/core/studio_lock.py status`.
   - Recover stale/expired locks: `python <RADK_ROOT>/core/studio_lock.py recover`.
3. **Built-in Roblox Studio Skills**:
   - Reuse `Roblox_Studio` built-in skills via `get_roblox_skill` (`rbx-unit-test`, `rbx-debug`, `rbx-perf-profiling`, `rbx-scene-analysis`, `rbx-network-simulator`, `rbx-device-simulator-lua`, `rbx-import-asset`, `rbx-docs-search`, `rbx-permissions`, `rbx-open-cloud-usage`).
