"""Evidence discovery and safe blob loading for RADK Viewer."""

from __future__ import annotations

import base64
import json
import os
from pathlib import Path
from typing import Any

MEDIA_TYPES = {
    ".glb": "model/gltf-binary",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
}
MAX_BLOB_BYTES = 20 * 1024 * 1024


def get_radk_root() -> Path:
    return Path(os.environ.get("RADK_ROOT", Path(__file__).resolve().parents[2])).resolve()


def _safe_json(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _artifact(run_dir: Path, recorded: Any, subdir: str = "") -> str | None:
    if not isinstance(recorded, str) or not recorded:
        return None
    path = Path(recorded)
    for candidate in (run_dir / path, run_dir / subdir / path.name):
        candidate = candidate.resolve()
        if candidate.is_relative_to(run_dir.resolve()) and candidate.is_file():
            return str(candidate)
    return None


def list_evidence(radk_root: Path | None = None) -> dict[str, Any]:
    root = (radk_root or get_radk_root()).resolve()
    ev_root = root / "evidence"
    assets: list[dict[str, Any]] = []
    playtests: list[dict[str, Any]] = []

    if not ev_root.exists():
        return {"assets": assets, "playtests": playtests}

    # Discover 3D asset pipelines (pipeline_result.json)
    for pr in sorted(ev_root.rglob("pipeline_result.json")):
        if not pr.resolve().is_relative_to(ev_root):
            continue
        d = pr.parent
        data = _safe_json(pr)
        if not data:
            continue
        preset = data.get("preset") or d.name
        ref_dir = ev_root / "phase02-artistic" / "references"
        ref_img = _artifact(d, data.get("reference_image"))
        if ref_img is None and ref_dir.exists():
            for cand in ref_dir.glob("*"):
                if (cand.resolve().is_relative_to(ev_root) and cand.suffix.lower() in {".jpg", ".jpeg", ".png"}
                        and (preset.split("_")[-1] in cand.name.lower() or preset in cand.name.lower())):
                    ref_img = str(cand)
                    break

        exports = data.get("exports") or {}
        assets.append({
            "name": preset,
            "run_id": d.parent.name if d.parent != ev_root else d.name,
            "dir": str(d),
            "glb_path": _artifact(d, exports.get("glb_path"), "exports"),
            "fbx_path": _artifact(d, exports.get("fbx_path"), "exports"),
            "before_contact_sheet": _artifact(d, data.get("before_contact_sheet")),
            "after_contact_sheet": _artifact(d, data.get("after_contact_sheet")),
            "reference_image": ref_img,
            "technical_qa": data.get("technical_qa") or {"status": data.get("status"), "qa": data.get("qa"), "glb_verification": data.get("glb_verification")},
            "glb_verification": data.get("glb_verification") or (data.get("technical_qa") or {}).get("glb_verification") or {},
            "artistic_qa": data.get("artistic_qa") or {"status": "PENDING_VISUAL_REVIEW"},
        })

    # Discover playtest runs (result.json without pipeline_result.json)
    for rj in sorted(ev_root.rglob("result.json")):
        if not rj.resolve().is_relative_to(ev_root):
            continue
        d = rj.parent
        if (d / "pipeline_result.json").exists():
            continue
        shots = sorted([str(p) for p in d.glob("*") if p.suffix.lower() in {".jpg", ".jpeg", ".png"}])
        playtests.append({
            "run_id": d.name,
            "dir": str(d),
            "result": _safe_json(rj),
            "console_summary": _safe_json(d / "console_summary.json"),
            "screenshots": shots,
        })

    return {"assets": assets, "playtests": playtests}


def load_safe_blob(path_str: str, radk_root: Path | None = None) -> dict[str, Any]:
    """Load a local binary (.glb/.png/.jpg) strictly confined to evidence/ or sandbox/."""
    root = (radk_root or get_radk_root()).resolve()
    target = Path(path_str).resolve()
    allowed_roots = [root / "evidence", root / "sandbox"]
    if not any(target.is_relative_to(ar) for ar in allowed_roots):
        raise PermissionError("Access denied outside evidence/ or sandbox/")
    mime = MEDIA_TYPES.get(target.suffix.lower())
    if mime is None:
        raise PermissionError("Only GLB, JPEG and PNG evidence is supported")
    if not target.exists() or not target.is_file():
        raise FileNotFoundError("Evidence blob not found")
    with target.open("rb") as blob:
        data = blob.read(MAX_BLOB_BYTES + 1)
    if len(data) > MAX_BLOB_BYTES:
        raise ValueError("Evidence blob exceeds 20 MiB")
    return {"ok": True, "path": str(target), "mime": mime, "base64": base64.b64encode(data).decode("ascii")}
