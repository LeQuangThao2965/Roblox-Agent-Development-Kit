"""Portable Blender headless runner for RADK."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import time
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

    # Keep Blender off the MCP stdio transport. Native renderer logs can
    # interleave even with a flushed Python print on Windows.
    with tempfile.TemporaryDirectory(prefix="radk-stage-") as tmp:
        result = Path(tmp) / "result.json"
        started = Path(tmp) / "started"
        deadline = time.monotonic() + timeout
        # A stalled native launch must not consume the entire stage budget.
        # Only our inspect stage emits the handshake before touching the asset.
        retry = (script_path.name == "run_stage.py" and script_args
                 and script_args[0] == "inspect_fix" and timeout >= 90)
        for attempt in range(2):
            with subprocess.Popen(
                cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace",
                env={**os.environ, "RADK_STAGE_RESULT": str(result),
                     "RADK_STAGE_STARTED": str(started)},
            ) as child:
                watch = retry and attempt == 0
                try:
                    try:
                        stdout, stderr = child.communicate(
                            timeout=35 if watch else deadline - time.monotonic())
                    except subprocess.TimeoutExpired:
                        if not watch or not started.exists():
                            raise
                        stdout, stderr = child.communicate(timeout=deadline - time.monotonic())
                except subprocess.TimeoutExpired as exc:
                    child.kill()
                    child.communicate()
                    if watch and not started.exists():
                        continue
                    phase = "inspection/render" if started.exists() else "startup"
                    raise RuntimeError(f"Blender timed out during {phase} ({timeout}s budget)") from exc
                proc = subprocess.CompletedProcess(cmd, child.returncode, stdout, stderr)
                break
        if proc.returncode == 0 and result.is_file():
            return json.loads(result.read_text(encoding="utf-8"))
    if proc.returncode != 0:
        tail = (proc.stderr or proc.stdout or "")[-1500:]
        raise RuntimeError(f"Blender exited with code {proc.returncode}: {tail}")

    try:
        return extract_json_payload(proc.stdout)
    except ValueError as exc:
        tail = (proc.stdout + "\n" + proc.stderr)[-2200:]
        raise RuntimeError(f"Blender did not return a result: {tail}") from exc
