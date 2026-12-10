"""Evidence bundle writer for RADK playtest runs."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path
from typing import Any

DEFAULT_EVIDENCE_ROOT = Path(os.environ.get("RADK_ROOT", Path(__file__).resolve().parent.parent)) / "evidence"


def save_evidence(
    run_id: str,
    result_data: dict[str, Any],
    console_summary: dict[str, Any] | None = None,
    screenshots: list[Path] | None = None,
    evidence_root: Path = DEFAULT_EVIDENCE_ROOT,
) -> dict[str, Any]:
    if not run_id or run_id in {".", ".."} or Path(run_id).name != run_id or any(char in run_id for char in "/\\:"):
        raise ValueError("Run ID must be a single directory name")
    run_dir = evidence_root / run_id
    if not run_dir.resolve().is_relative_to(evidence_root.resolve()):
        raise ValueError("Run directory resolves outside evidence root")
    run_dir.mkdir(parents=True, exist_ok=True)

    result_path = run_dir / "result.json"
    result_path.write_text(json.dumps(result_data, indent=2), encoding="utf-8")

    console_path = None
    if console_summary is not None:
        console_path = run_dir / "console_summary.json"
        console_path.write_text(json.dumps(console_summary, indent=2), encoding="utf-8")

    copied_shots: list[str] = []
    for shot in screenshots or []:
        if shot.exists():
            dest = run_dir / shot.name
            shutil.copy2(shot, dest)
            copied_shots.append(str(dest))

    return {
        "ok": True,
        "run_id": run_id,
        "evidence_dir": str(run_dir),
        "result_json": str(result_path),
        "console_summary_json": str(console_path) if console_path else None,
        "screenshots": copied_shots,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Save RADK playtest evidence bundle")
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--result-json", type=Path, required=True)
    parser.add_argument("--console-json", type=Path)
    parser.add_argument("--screenshot", type=Path, action="append", default=[])
    parser.add_argument("--evidence-root", type=Path, default=DEFAULT_EVIDENCE_ROOT)
    args = parser.parse_args(argv)

    result_data = json.loads(args.result_json.read_text(encoding="utf-8"))
    console_data = json.loads(args.console_json.read_text(encoding="utf-8")) if args.console_json else None
    summary = save_evidence(args.run_id, result_data, console_data, args.screenshot, args.evidence_root)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
