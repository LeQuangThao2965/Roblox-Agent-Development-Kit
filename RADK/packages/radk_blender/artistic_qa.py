"""Artistic QA rubric & reference comparison utilities (separate from Technical QA)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

ARTISTIC_DIMENSIONS = (
    "silhouette",
    "proportions",
    "functional_readability",
    "material_hierarchy",
    "surface_detail",
    "reference_alignment",
)


def evaluate_artistic_review(
    scores: dict[str, int],
    notes: dict[str, str] | None = None,
    unresolved_visual_defects: list[str] | None = None,
) -> dict[str, Any]:
    """Evaluate artistic QA scores (1-5). Every dimension must be >= 4 and 0 unresolved defects."""
    defects = list(unresolved_visual_defects or [])
    missing = [d for d in ARTISTIC_DIMENSIONS if d not in scores]
    low = [d for d in ARTISTIC_DIMENSIONS if scores.get(d, 0) < 4]
    passed = (len(missing) == 0) and (len(low) == 0) and (len(defects) == 0)
    return {
        "status": "PASS" if passed else "FAIL",
        "production_ready": passed,
        "scores": {d: int(scores.get(d, 0)) for d in ARTISTIC_DIMENSIONS},
        "low_dimensions": low,
        "missing_dimensions": missing,
        "unresolved_visual_defects": defects,
        "notes": notes or {},
    }


def compose_reference_comparison(ref_path: Path, after_sheet_path: Path, out_path: Path, title: str) -> str:
    if not ref_path.exists() or not after_sheet_path.exists():
        return ""
    ref = Image.open(ref_path).convert("RGB")
    after = Image.open(after_sheet_path).convert("RGB")
    target_h = after.height
    ref_w = int(ref.width * (target_h / max(ref.height, 1)))
    ref_resized = ref.resize((ref_w, target_h), Image.Resampling.LANCZOS)

    canvas = Image.new("RGB", (ref_w + after.width + 16, target_h + 36), (24, 26, 32))
    draw = ImageDraw.Draw(canvas)
    draw.text((12, 10), title, fill=(240, 240, 245))
    canvas.paste(ref_resized, (0, 36))
    canvas.paste(after, (ref_w + 16, 36))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path)
    return str(out_path)
