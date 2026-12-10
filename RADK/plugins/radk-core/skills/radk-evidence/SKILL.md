---
name: radk-evidence
description: Bounded console deduplication and checkpoint evidence archiving for RADK playtest runs.
---

# RADK Evidence Collection

1. **Deduplicate Console Logs**:
   - Pipe raw `get_console_output` text into `python <RADK_ROOT>/core/console_dedup.py --max-lines 50`.
   - Output is bounded JSON sorted `Error` -> `Warn` -> `Info` with `(xN)` repeat counts.
2. **Archive Evidence Bundle**:
   - Store `result.json`, `console_summary.json`, and checkpoint screenshots under `<RADK_ROOT>/evidence/<run_id>/` using `<RADK_ROOT>/core/evidence_store.py`.
3. **Inspect Visuals**:
   - Open saved `.jpg`/`.png` screenshots with the host's image viewer to verify visual state before reporting PASS. Publish only reviewed evidence that excludes player names, identifiers and private assets.
