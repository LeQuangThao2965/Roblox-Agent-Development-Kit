"""End-to-end RADK Blender pipeline: Build -> Render -> Inspect -> Fix -> Re-render -> Export -> Verify."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

from .blender_runner import run_blender_script
from .glb_verifier import verify_glb

RUN_STAGE_SCRIPT = Path(__file__).resolve().parent / "blender_scripts" / "run_stage.py"


def build_contact_sheet(image_paths: list[Path], out_path: Path, title: str) -> str:
    imgs = [Image.open(p).convert("RGB") for p in image_paths[:4] if p.exists()]
    if not imgs:
        return ""
    w, h = imgs[0].size
    sheet = Image.new("RGB", (w * 2, h * 2 + 36), (28, 30, 36))
    draw = ImageDraw.Draw(sheet)
    draw.text((12, 10), title, fill=(240, 240, 245))
    positions = [(0, 36), (w, 36), (0, 36 + h), (w, 36 + h)]
    labels = ["front_34", "back_34", "side_right", "top_iso"]
    for idx, img in enumerate(imgs):
        px, py = positions[idx]
        sheet.paste(img, (px, py))
        draw.rectangle([px + 6, py + 6, px + 110, py + 26], fill=(0, 0, 0))
        draw.text((px + 12, py + 9), labels[idx], fill=(255, 255, 255))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)
    return str(out_path)


def run_pipeline(
    preset: str,
    out_dir: Path,
    inject_defects: bool = False,
    max_tris: int = 10_000,
    resolution: int = 512,
    reference: Path | None = None,
) -> dict[str, Any]:
    out_dir = out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    if reference is not None:
        with Image.open(reference) as image:
            clean_reference = image.convert("RGB")
            clean_reference.info.clear()
            clean_reference.save(out_dir / "reference.png")

    # 1. Build + Render (Before)
    build_args = [
        "build",
        "--preset", preset,
        "--out-dir", str(out_dir),
        "--render-prefix", "before",
        "--resolution", str(resolution),
    ]
    if inject_defects:
        build_args.append("--inject-defects")
    build_res = run_blender_script(RUN_STAGE_SCRIPT, build_args)
    before_sheet = build_contact_sheet(
        [Path(p) for p in build_res.get("renders", [])],
        out_dir / "before_contact_sheet.png",
        f"{preset} - BEFORE QA",
    )

    # 2. Inspect + Auto-Fix + Re-render (After) + Export (GLB/FBX)
    fix_args = [
        "inspect_fix",
        "--blend", build_res["blend_path"],
        "--out-dir", str(out_dir),
        "--asset-name", preset,
        "--max-tris", str(max_tris),
        "--render-prefix", "after",
        "--resolution", str(resolution),
        "--export",
    ]
    fix_res = run_blender_script(RUN_STAGE_SCRIPT, fix_args)
    after_sheet = build_contact_sheet(
        [Path(p) for p in fix_res.get("renders", [])],
        out_dir / "after_contact_sheet.png",
        f"{preset} - AFTER AUTO-FIX",
    )

    # 3. Verify exported GLB & FBX
    exports = fix_res.get("exports", {})
    glb_check = verify_glb(Path(exports["glb_path"]), Path(exports["fbx_path"]))

    ok = bool(fix_res.get("ok") and glb_check.get("ok"))
    summary = {
        "ok": ok,
        "status": "PASS" if ok else "FAIL",
        "technical_qa": {
            "status": "PASS" if ok else "FAIL",
            "qa": fix_res["qa"],
            "glb_verification": glb_check,
        },
        "artistic_qa": {
            "status": "PENDING_VISUAL_REVIEW",
            "production_ready": False,
        },
        "visual_inspection_required": True,
        "preset": preset,
        "inject_defects": inject_defects,
        "blend_path": build_res["blend_path"],
        "fixed_blend_path": fix_res["fixed_blend_path"],
        "before_contact_sheet": before_sheet,
        "after_contact_sheet": after_sheet,
        "reference_image": "reference.png" if reference is not None else None,
        "qa": fix_res["qa"],
        "exports": exports,
        "glb_verification": glb_check,
    }
    (out_dir / "pipeline_result.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run RADK Blender Build->Render->Inspect->Fix->Re-render->Export pipeline")
    parser.add_argument("--preset", choices=["stylized_crate", "stylized_street_lamp"], required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--inject-defects", action="store_true")
    parser.add_argument("--max-tris", type=int, default=10_000)
    parser.add_argument("--resolution", type=int, default=512)
    parser.add_argument("--reference", type=Path, help="Attach a local visual reference to the evidence bundle")
    args = parser.parse_args(argv)
    res = run_pipeline(args.preset, args.out_dir, args.inject_defects, args.max_tris, args.resolution, args.reference)
    print(json.dumps(res, indent=2))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
