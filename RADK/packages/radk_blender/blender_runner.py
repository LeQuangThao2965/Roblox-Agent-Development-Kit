"""Portable Blender headless runner for RADK."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any

JSON_START = "RADK_JSON_START"
JSON_END = "RADK_JSON_END"


def find_blender_bin() -> Path:
    env_bin = os.environ.get("RADK_BLENDER_BIN")
    if env_bin and Path(env_bin).exists():
        return Path(env_bin)

    which_bin = shutil.which("blender")
    if which_bin:
        return Path(which_bin)

    candidates: list[Path] = []
    if os.name == "nt":
        base = Path(r"C:\Program Files\Blender Foundation")
        if base.exists():
            candidates.extend(sorted(base.glob("Blender */blender.exe"), reverse=True))
    else:
        candidates.extend([
            Path("/Applications/Blender.app/Contents/MacOS/Blender"),
            Path("/usr/bin/blender"),
            Path("/usr/local/bin/blender"),
        ])

    for cand in candidates:
        if cand.exists():
            return cand
    raise FileNotFoundError("Blender executable not found. Set RADK_BLENDER_BIN or add blender to PATH.")


def extract_json_payload(stdout: str) -> dict[str, Any]:
    start_idx = stdout.rfind(JSON_START)
    end_idx = stdout.rfind(JSON_END)
    if start_idx == -1 or end_idx == -1 or end_idx <= start_idx:
        raise ValueError("Blender output missing RADK_JSON_START/RADK_JSON_END markers")
    raw = stdout[start_idx + len(JSON_START):end_idx].strip()
    return json.loads(raw)


def run_blender_script(
    script_path: Path,
    script_args: list[str] | None = None,
    timeout: int = 180,
    factory_startup: bool = True,
) -> dict[str, Any]:
    blender_bin = find_blender_bin()
    cmd = [str(blender_bin), "--background"]
    if factory_startup:
        cmd.append("--factory-startup")
    cmd.extend(["--python-exit-code", "1", "--python", str(script_path.resolve()), "--", *(script_args or [])])

    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )
    if proc.returncode != 0:
        tail = (proc.stderr or proc.stdout or "")[-1500:]
        raise RuntimeError(f"Blender exited with code {proc.returncode}: {tail}")

    try:
        return extract_json_payload(proc.stdout)
    except ValueError as exc:
        tail = (proc.stdout + "\n" + proc.stderr)[-2200:]
        raise RuntimeError(f"Blender did not return a result: {tail}") from exc
