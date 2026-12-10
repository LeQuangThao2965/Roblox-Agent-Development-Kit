"""Bounded connection recovery and graceful fallback helpers for RADK."""

from __future__ import annotations

import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any, Callable


def get_radk_root() -> Path:
    return Path(os.environ.get("RADK_ROOT", Path(__file__).resolve().parent.parent)).resolve()


def bounded_retry(
    fn: Callable[[], Any],
    max_retries: int = 2,
    base_delay: float = 0.5,
) -> dict[str, Any]:
    """Execute fn with strictly capped retries (never infinite loops)."""
    cap = max(0, min(int(max_retries), 2))
    last_err = ""
    for attempt in range(1, cap + 2):
        try:
            return {"ok": True, "attempts": attempt, "result": fn()}
        except Exception as exc:
            last_err = str(exc)
            if attempt <= cap:
                time.sleep(base_delay * attempt)
    return {"ok": False, "attempts": cap + 1, "error": last_err, "degraded_mode": "retry_exhausted"}


def ensure_web_viewer_fallback(
    host: str = "127.0.0.1",
    port: int = 18765,
    radk_root: Path | None = None,
) -> dict[str, Any]:
    """Probe local Web Viewer; if not running, start it detached and probe up to 2 times."""
    url = f"http://{host}:{port}/api/evidence"
    root = (radk_root or get_radk_root()).resolve()

    def _probe() -> bool:
        with urllib.request.urlopen(url, timeout=1.5) as resp:
            return resp.status == 200

    try:
        if _probe():
            return {"ok": True, "mode": "web_fallback", "url": f"http://{host}:{port}/", "started": False}
    except Exception:
        pass

    env = os.environ.copy()
    env["PYTHONPATH"] = str(root / "packages")
    env["RADK_ROOT"] = str(root)
    creationflags = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0
    subprocess.Popen(
        [sys.executable, "-m", "radk_viewer.web_fallback", "--host", host, "--port", str(port)],
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=creationflags,
    )
    res = bounded_retry(_probe, max_retries=2, base_delay=0.5)
    return {
        "ok": res["ok"],
        "mode": "web_fallback",
        "url": f"http://{host}:{port}/",
        "started": res["ok"],
        "error": res.get("error"),
    }


def studio_offline_report(reason: str) -> dict[str, Any]:
    """Return honest degraded-mode status when Roblox Studio MCP is disconnected."""
    return {
        "ok": False,
        "degraded_mode": "studio_offline",
        "blender_available": True,
        "evidence_available": True,
        "live_playtest_executed": False,
        "reason": reason,
    }
