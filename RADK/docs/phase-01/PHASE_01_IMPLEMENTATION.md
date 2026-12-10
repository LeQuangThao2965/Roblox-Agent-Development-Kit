# RADK Phase 01 â€” Implementation Summary (`radk-core`)

## 1. Core Deterministic Engines (`<RADK_ROOT>\core\`)
- `studio_lock.py`: Atomic per-`studio_id` lockfile manager (`O_CREAT | O_EXCL`) with `acquire`, `release`, `release-owner`, `status`, `recover`, same-owner re-entrancy, TTL expiration, `pid=0` cross-process CLI/hook support, and dead-PID recovery.
- `console_dedup.py`: Deduplicates console lines with `(xN)` counts, sorts `Error` -> `Warn` -> `Info`, and caps output at 50 unique lines.
- `evidence_store.py`: Archives `result.json`, `console_summary.json`, and checkpoint screenshots under `<RADK_ROOT>\evidence\<run_id>\`.
- `validate_plugin.py`: Strict JSONC/YAML/hook/agent validator compensating for unavailable `agy` CLI.
- `playtest_harness.lua`: Deterministic Luau assertion helper returning compact JSON via `HttpService:JSONEncode`.

## 2. `radk-core` Plugin (`<RADK_ROOT>\plugins\radk-core\`)
- `plugin.json`, `assets/logo.svg`, `README.md`
- `rules/AGENTS.md`: Studio safety, concurrency lock, real-input playtesting, token-efficiency guardrails, model routing.
- `hooks.json` + `hooks/studio_lock_hook.py`: `PreToolUse`, `PostToolUse`, and `Stop` lifecycle hooks for `Roblox_Studio` mutating/playtest calls.
- `skills/`: `radk-playtest`, `radk-evidence`, `radk-studio-ops`.
- `agents/`: `radk-researcher` (`flash`), `radk-playtester` (`flash`), `radk-coder` (`inherit`), `radk-reviewer` (`pro`).

## 3. Lifecycle Scripts & Test Place
- `<RADK_ROOT>\scripts\install.ps1`, `doctor.ps1`, `uninstall.ps1`
- `<RADK_ROOT>\test-places\radk_playtest_sandbox.rbxlx`
- `<RADK_ROOT>\tests\test_phase01_unit.py`
