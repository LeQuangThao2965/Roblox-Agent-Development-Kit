"""Unified Blender-side stage runner for build, inspect_fix, render, and export."""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import bpy  # noqa: E402
from export_asset import export_roblox_bundle  # noqa: E402
from mesh_inspector import inspect_and_fix  # noqa: E402
from multi_angle_render import render_four_angles  # noqa: E402
from presets import build_stylized_crate, build_stylized_street_lamp  # noqa: E402

JSON_START = "RADK_JSON_START"
JSON_END = "RADK_JSON_END"


def _emit(payload: dict) -> None:
    data = json.dumps(payload)
    if result := os.environ.get("RADK_STAGE_RESULT"):
        Path(result).write_text(data, encoding="utf-8")
    else:
        print(f"{JSON_START}\n{data}\n{JSON_END}", flush=True)


def main() -> int:
    if started := os.environ.get("RADK_STAGE_STARTED"):
        Path(started).touch()
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_b = sub.add_parser("build")
    p_b.add_argument("--preset", choices=["stylized_crate", "stylized_street_lamp"], required=True)
    p_b.add_argument("--out-dir", type=Path, required=True)
    p_b.add_argument("--inject-defects", action="store_true")
    p_b.add_argument("--render-prefix", default="")
    p_b.add_argument("--resolution", type=int, default=512)

    p_i = sub.add_parser("inspect_fix")
    p_i.add_argument("--blend", type=Path, required=True)
    p_i.add_argument("--out-dir", type=Path, required=True)
    p_i.add_argument("--asset-name", required=True)
    p_i.add_argument("--max-tris", type=int, default=10_000)
    p_i.add_argument("--render-prefix", default="after")
    p_i.add_argument("--resolution", type=int, default=512)
    p_i.add_argument("--export", action="store_true")

    args = parser.parse_args(argv)
    args.out_dir = args.out_dir.resolve()
    args.out_dir.mkdir(parents=True, exist_ok=True)

    if args.cmd == "build":
        if args.preset == "stylized_crate":
            info = build_stylized_crate(inject_defects=args.inject_defects)
        else:
            info = build_stylized_street_lamp(inject_defects=args.inject_defects)
        blend_path = args.out_dir / f"{args.preset}.blend"
        bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
        renders = []
        if args.render_prefix:
            renders = render_four_angles(args.out_dir / "renders", args.render_prefix, resolution=args.resolution)
        _emit({"ok": True, "blend_path": str(blend_path), "renders": renders, **info})
        return 0

    if args.cmd == "inspect_fix":
        start = time.monotonic()
        def checkpoint(stage):
            with (args.out_dir / "inspect.log").open("a", encoding="utf-8") as f:
                print(f"{os.getpid()} {time.monotonic()-start:.3f}s {stage}", file=f)
        checkpoint("open")
        bpy.ops.wm.open_mainfile(filepath=str(args.blend))
        checkpoint("inspect")
        qa = inspect_and_fix(max_tris=args.max_tris)
        checkpoint("save")
        fixed_blend = args.out_dir / f"{args.asset_name}_fixed.blend"
        bpy.ops.wm.save_as_mainfile(filepath=str(fixed_blend))
        checkpoint("render")
        renders = render_four_angles(args.out_dir / "renders", args.render_prefix, resolution=args.resolution)
        checkpoint("rendered")
        exports = export_roblox_bundle(args.out_dir / "exports", args.asset_name) if args.export else {}
        _emit({
            "ok": qa["passed"],
            "fixed_blend_path": str(fixed_blend),
            "qa": qa,
            "renders": renders,
            "exports": exports,
        })
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
