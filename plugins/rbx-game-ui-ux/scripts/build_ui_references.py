"""Build and populate categorized Roblox UI/UX visual references across 7 themes."""

from __future__ import annotations

import argparse
import io
import json
import sys
import urllib.request
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
REFS_ROOT = PLUGIN_ROOT / "References"

THEMES: list[dict[str, Any]] = [
    {
        "folder": "01-battlegrounds-combat",
        "title": "Battlegrounds & Competitive Combat HUD",
        "genres": "Battlegrounds, Arena Fighters, PvP Action",
        "bg": (15, 23, 42),
        "panel": (30, 41, 59),
        "stroke": (148, 163, 184),
        "accent": (34, 211, 238),
        "warn": (245, 158, 11),
        "text": (248, 250, 252),
        "corner": "UDim.new(0, 8)",
        "stroke_px": 2,
        "font_title": "Enum.Font.GothamBlack",
        "font_body": "Enum.Font.GothamMedium",
        "motion": "Fast Back-Out snap (0.12s), server-time cooldown wipe, ghost-damage trail (0.25s hold)",
        "urls": [
            "https://devforum-uploads.s3.dualstack.us-east-2.amazonaws.com/uploads/original/5X/f/2/8/4/f28452d146d9cfd641f0d56d6cbec2616bc9c3bc.jpeg",
            "https://devforum-uploads.s3.dualstack.us-east-2.amazonaws.com/uploads/original/4X/c/b/1/cb12aefda7d929e587e83e0642fc53b6117ecebf.png",
            "https://devforum-uploads.s3.dualstack.us-east-2.amazonaws.com/uploads/optimized/5X/c/7/2/7/c727eaedf714479517a6dd0abe41107b5b952a17_2_690x346.jpeg",
            "https://devforum-uploads.s3.dualstack.us-east-2.amazonaws.com/uploads/original/5X/a/8/6/3/a863798d977b86c63a9653898d37e3712ef37163.png",
        ],
    },
    {
        "folder": "02-anime-action-gacha",
        "title": "Anime Action & Gacha RPG",
        "genres": "Anime RPG, Summon/Gacha, Boss Rush",
        "bg": (18, 16, 36),
        "panel": (34, 28, 66),
        "stroke": (167, 139, 250),
        "accent": (244, 63, 94),
        "warn": (251, 191, 36),
        "text": (250, 250, 255),
        "corner": "UDim.new(0, 6)",
        "stroke_px": 2,
        "font_title": "Enum.Font.GothamBlack",
        "font_body": "Enum.Font.GothamBold",
        "motion": "Diagonal skewed highlight bars, high-contrast Elastic/Back popups, radiant ult aura",
        "urls": [
            "https://devforum-uploads.s3.dualstack.us-east-2.amazonaws.com/uploads/original/5X/d/5/4/b/d54b1f1e6c8848dbf83c564e00bd5c1cbdc93200.jpeg",
            "https://devforum-uploads.s3.dualstack.us-east-2.amazonaws.com/uploads/optimized/5X/8/3/9/c/839cb653d954ed242a084f7c8fe7cdfb87168565_2_690x388.jpeg",
            "https://devforum-uploads.s3.dualstack.us-east-2.amazonaws.com/uploads/optimized/5X/9/4/f/8/94f89b9638d72017687f63178528d68e9f345d2c_2_690x388.jpeg",
            "https://devforum-uploads.s3.dualstack.us-east-2.amazonaws.com/uploads/optimized/5X/0/d/9/2/0d9270771946cd521241caae5001ed37ad111349_2_690x388.jpeg",
        ],
    },
    {
        "folder": "03-simulator-casual-cartoon",
        "title": "Simulator & Casual Cartoon",
        "genres": "Pet Simulators, Tycoons, Obby, Casual",
        "bg": (30, 64, 175),
        "panel": (59, 130, 246),
        "stroke": (255, 255, 255),
        "accent": (34, 197, 94),
        "warn": (250, 204, 21),
        "text": (255, 255, 255),
        "corner": "UDim.new(0, 16)",
        "stroke_px": 4,
        "font_title": "Enum.Font.FredokaOne",
        "font_body": "Enum.Font.GothamBold",
        "motion": "Bouncy UIScale squish (1.12 hover / 0.90 press), glossy top highlight, coin counter pop",
        "urls": [
            "https://devforum-uploads.s3.dualstack.us-east-2.amazonaws.com/uploads/original/4X/f/1/b/f1b531e7b6ed05e7d7affd37445f643ffcfd645b.png",
            "https://devforum-uploads.s3.dualstack.us-east-2.amazonaws.com/uploads/original/4X/7/d/3/7d3ac60e32ac481ee100629066ea49bc71260303.png",
            "https://devforum-uploads.s3.dualstack.us-east-2.amazonaws.com/uploads/original/4X/f/1/d/f1d5a3daf4ccd2937b3bd0755eb9ad6d3b837271.jpeg",
            "https://devforum-uploads.s3.dualstack.us-east-2.amazonaws.com/uploads/original/5X/4/9/a/d/49ad89a60770f309da056d397f0345e5e145b003.png",
        ],
    },
    {
        "folder": "04-scifi-cyberpunk-tactical",
        "title": "Sci-Fi, Cyberpunk & Tactical HUD",
        "genres": "FPS, Mech, Space, Cyberpunk",
        "bg": (8, 20, 32),
        "panel": (14, 42, 64),
        "stroke": (6, 182, 212),
        "accent": (34, 211, 238),
        "warn": (249, 115, 22),
        "text": (224, 242, 254),
        "corner": "UDim.new(0, 4)",
        "stroke_px": 1,
        "font_title": "Enum.Font.RobotoMono",
        "font_body": "Enum.Font.GothamMedium",
        "motion": "Crisp 0.08s Quad/Expo telemetry reveal, scanline-style translucent brackets",
        "urls": [
            "https://devforum-uploads.s3.dualstack.us-east-2.amazonaws.com/uploads/original/5X/2/d/2/9/2d29fdae168b5e77ff8b38db8af7e87925ad19dc.jpeg",
            "https://devforum-uploads.s3.dualstack.us-east-2.amazonaws.com/uploads/original/5X/d/8/0/2/d8020ef50bf70cc359bfefc3224ab3dfac25051d.jpeg",
            "https://devforum-uploads.s3.dualstack.us-east-2.amazonaws.com/uploads/original/5X/9/a/3/e/9a3e29b65b51b59e500dd2e8d5efe7d1df909bd6.jpeg",
            "https://devforum-uploads.s3.dualstack.us-east-2.amazonaws.com/uploads/original/5X/d/5/b/d/d5bdcdec102c47097528015fa3bd3388dfe01774.jpeg",
        ],
    },
    {
        "folder": "05-horror-survival-grunge",
        "title": "Horror & Survival Grunge",
        "genres": "Horror, Escape, Survival, Mystery",
        "bg": (14, 14, 16),
        "panel": (28, 25, 27),
        "stroke": (113, 113, 122),
        "accent": (185, 28, 28),
        "warn": (217, 119, 6),
        "text": (228, 228, 231),
        "corner": "UDim.new(0, 2)",
        "stroke_px": 1,
        "font_title": "Enum.Font.SpecialElite",
        "font_body": "Enum.Font.Gotham",
        "motion": "Slow atmospheric fade (0.28s), low-opacity HUD, subtle red heartbeat pulse on low HP",
        "urls": [
            "https://devforum-uploads.s3.dualstack.us-east-2.amazonaws.com/uploads/original/5X/b/5/4/f/b54f0cdb6eab09d49e53d814930ce14505c88cfd.png",
            "https://devforum-uploads.s3.dualstack.us-east-2.amazonaws.com/uploads/original/4X/b/5/0/b50b75d8e431ce462d407f7070fc63ae1b3ac6c7.jpeg",
            "https://devforum-uploads.s3.dualstack.us-east-2.amazonaws.com/uploads/original/5X/2/8/9/7/28970e59c087ee4231bdd98f6919afee3f4fac71.png",
            "https://devforum-uploads.s3.dualstack.us-east-2.amazonaws.com/uploads/original/5X/6/e/2/a/6e2a9a1ba4c5d2e4cfb94a1bbefb8c03a002c76c.jpeg",
        ],
    },
    {
        "folder": "06-fantasy-medieval-rpg",
        "title": "Fantasy & Medieval RPG",
        "genres": "Open-World RPG, Dungeon Crawler, Medieval",
        "bg": (32, 24, 18),
        "panel": (54, 40, 30),
        "stroke": (212, 175, 55),
        "accent": (234, 179, 8),
        "warn": (220, 38, 38),
        "text": (254, 243, 199),
        "corner": "UDim.new(0, 8)",
        "stroke_px": 2,
        "font_title": "Enum.Font.Merriweather",
        "font_body": "Enum.Font.GothamMedium",
        "motion": "Warm parchment/wood reveal (0.20s), gold border highlight on hover",
        "urls": [
            "https://devforum-uploads.s3.dualstack.us-east-2.amazonaws.com/uploads/optimized/4X/2/a/3/2a3668f13a514a99bd60ea7cb2ba83fbde987433_2_690x388.jpeg",
            "https://devforum-uploads.s3.dualstack.us-east-2.amazonaws.com/uploads/original/4X/0/5/2/05296a9e3d8929b4e8accb5b79c480d3bc0f6724.jpeg",
            "https://devforum-uploads.s3.dualstack.us-east-2.amazonaws.com/uploads/optimized/4X/3/7/4/374243f56c768a43c559eb982b9db5a0f9affa86_2_690x404.png",
            "https://devforum-uploads.s3.dualstack.us-east-2.amazonaws.com/uploads/optimized/4X/a/1/1/a11e2759c0a87428eababce501d0106a6cd60069_2_690x407.png",
        ],
    },
    {
        "folder": "07-minimalist-modern-clean",
        "title": "Minimalist & Modern Clean HUD",
        "genres": "Settings, Dashboards, Competitive Utility, Lobby",
        "bg": (17, 24, 39),
        "panel": (31, 41, 55),
        "stroke": (75, 85, 99),
        "accent": (59, 130, 246),
        "warn": (16, 185, 129),
        "text": (243, 244, 246),
        "corner": "UDim.new(0, 10)",
        "stroke_px": 1,
        "font_title": "Enum.Font.GothamBold",
        "font_body": "Enum.Font.Gotham",
        "motion": "Subtle 1.04 UIScale hover, strict 8pt spacing, CanvasGroup smooth fades",
        "urls": [
            "https://devforum-uploads.s3.dualstack.us-east-2.amazonaws.com/uploads/original/5X/a/8/9/f/a89f37fc0986c699b3ef4873f72781be7afc7d89.jpeg",
            "https://devforum-uploads.s3.dualstack.us-east-2.amazonaws.com/uploads/original/5X/a/2/7/2/a2721513308bfdfe15de013f556faf30367639ee.png",
            "https://devforum-uploads.s3.dualstack.us-east-2.amazonaws.com/uploads/optimized/5X/7/1/7/8/717820f16381bd7aa904350d51e0cd9b5b2998b2_2_690x373.jpeg",
            "https://devforum-uploads.s3.dualstack.us-east-2.amazonaws.com/uploads/optimized/5X/a/3/f/8/a3f8f2978524d0605c2cc972e1c01239f1b6dfd5_2_690x411.png",
        ],
    },
]


def _render_blueprint_board(theme: dict[str, Any], out_path: Path) -> None:
    w, h = 1280, 720
    img = Image.new("RGB", (w, h), theme["bg"])
    draw = ImageDraw.Draw(img)

    # Header bar
    draw.rectangle([0, 0, w, 84], fill=theme["panel"])
    draw.line([(0, 84), (w, 84)], fill=theme["stroke"], width=2)
    draw.text((36, 28), f"UI THEME BLUEPRINT: {theme['title'].upper()}", fill=theme["text"])

    # 60-30-10 Color Swatches
    swatches = [
        ("60% BG", theme["bg"]),
        ("30% PANEL", theme["panel"]),
        ("STROKE", theme["stroke"]),
        ("10% ACCENT", theme["accent"]),
        ("ALERT", theme["warn"]),
    ]
    for i, (label, col) in enumerate(swatches):
        x = 36 + i * 240
        draw.rounded_rectangle([x, 112, x + 216, 202], radius=10, fill=col, outline=theme["stroke"], width=2)
        draw.text((x + 12, 210), f"{label} {col}", fill=theme["text"])

    # Sample Modal Card (left)
    draw.rounded_rectangle([36, 255, 620, 670], radius=14, fill=theme["panel"], outline=theme["stroke"], width=3)
    draw.text((64, 280), "SAMPLE MODAL / HUD ANATOMY", fill=theme["text"])
    draw.rounded_rectangle([64, 325, 592, 365], radius=8, fill=theme["bg"], outline=theme["stroke"], width=2)
    draw.rounded_rectangle([68, 329, 430, 361], radius=6, fill=theme["accent"])
    draw.text((80, 338), "HEALTH / ENERGY BAR (PRIMARY + GHOST)", fill=theme["bg"])

    # Skill Slots Row
    for idx in range(4):
        sx = 64 + idx * 134
        draw.rounded_rectangle([sx, 405, sx + 112, 517], radius=12, fill=theme["bg"], outline=theme["stroke"], width=3)
        draw.rounded_rectangle([sx + 8, 413, sx + 38, 437], radius=6, fill=theme["accent"])
        draw.text((sx + 16, 419), str(idx + 1), fill=theme["bg"])
        draw.text((sx + 24, 462), f"SKILL {idx + 1}", fill=theme["text"])

    # CTA Button
    draw.rounded_rectangle([64, 560, 320, 624], radius=10, fill=theme["accent"], outline=theme["stroke"], width=2)
    draw.text((135, 585), "PRIMARY CTA", fill=theme["bg"])

    # Right Spec Card
    draw.rounded_rectangle([656, 255, 1244, 670], radius=14, fill=theme["panel"], outline=theme["stroke"], width=2)
    specs = [
        f"Genres: {theme['genres']}",
        f"UICorner: {theme['corner']}",
        f"UIStroke Thickness: {theme['stroke_px']} px",
        f"Title Font: {theme['font_title']}",
        f"Body Font: {theme['font_body']}",
        f"Motion Feel: {theme['motion']}",
        "Layout Rule: 1920x1080 + Root UIScale",
        "Button Rule: Animate child UIScale (never Slot.Size)",
    ]
    for j, line in enumerate(specs):
        draw.text((684, 286 + j * 44), line, fill=theme["text"])

    img.info.clear()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, format="PNG")


def _download_image(url: str, out_path: Path) -> bool:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) RADK-UI-Ref/1.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        raw = resp.read()
    with Image.open(io.BytesIO(raw)) as img:
        clean = img.convert("RGB")
        clean.info.clear()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        clean.save(out_path, format="PNG")
    return True


def _write_theme_md(theme: dict[str, Any], theme_dir: Path, downloaded: list[tuple[str, str]]) -> None:
    lines = [
        f"# {theme['title']}",
        "",
        f"- **Best for**: {theme['genres']}",
        f"- **60% Background**: `Color3.fromRGB{theme['bg']}`",
        f"- **30% Panel**: `Color3.fromRGB{theme['panel']}`",
        f"- **Stroke**: `Color3.fromRGB{theme['stroke']}` (`Thickness = {theme['stroke_px']}`)",
        f"- **10% Accent**: `Color3.fromRGB{theme['accent']}`",
        f"- **Alert / Highlight**: `Color3.fromRGB{theme['warn']}`",
        f"- **Text**: `Color3.fromRGB{theme['text']}`",
        f"- **Corner**: `{theme['corner']}`",
        f"- **Fonts**: `{theme['font_title']}` (titles) / `{theme['font_body']}` (body)",
        f"- **Motion**: {theme['motion']}",
        "",
        "## Visual Reference Files",
        "- `blueprint_tokens.png` — Generated palette & component anatomy board",
    ]
    for fname, url in downloaded:
        lines.append(f"- `{fname}` — Source: {url}")
    (theme_dir / "THEME.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_all(skip_existing: bool = False, offline: bool = False) -> dict[str, Any]:
    REFS_ROOT.mkdir(parents=True, exist_ok=True)
    index_lines = [
        "# Roblox UI/UX Visual Reference Library",
        "",
        "Inspect the matching theme folder **before** building or restyling any Roblox UI (no web search needed).",
        "",
        "| Theme Folder | Best For | Files |",
        "| :--- | :--- | :--- |",
    ]
    summary: dict[str, Any] = {
        "themes": 0,
        "blueprints": 0,
        "blueprints_ready": 0,
        "downloaded": 0,
        "skipped": 0,
        "failed": [],
    }

    for theme in THEMES:
        tdir = REFS_ROOT / theme["folder"]
        tdir.mkdir(parents=True, exist_ok=True)
        bp_path = tdir / "blueprint_tokens.png"
        if not (skip_existing and bp_path.exists()):
            _render_blueprint_board(theme, bp_path)
            summary["blueprints"] += 1
        if bp_path.exists():
            summary["blueprints_ready"] += 1

        downloaded_items: list[tuple[str, str]] = []
        for idx, url in enumerate(theme["urls"], start=1):
            fname = f"ref_{idx:02d}.png"
            fpath = tdir / fname
            if skip_existing and fpath.exists():
                summary["skipped"] += 1
                downloaded_items.append((fname, url))
                continue
            if offline:
                continue
            try:
                _download_image(url, fpath)
                summary["downloaded"] += 1
                downloaded_items.append((fname, url))
            except Exception as exc:
                summary["failed"].append({"theme": theme["folder"], "file": fname, "error": str(exc)})

        _write_theme_md(theme, tdir, downloaded_items)
        summary["themes"] += 1
        files_desc = ["`THEME.md`", "`blueprint_tokens.png`"]
        if downloaded_items:
            files_desc.extend(f"`{fname}`" for fname, _ in downloaded_items)
        index_lines.append(f"| `{theme['folder']}/` | {theme['genres']} | {', '.join(files_desc)} |")

    (REFS_ROOT / "INDEX.md").write_text("\n".join(index_lines) + "\n", encoding="utf-8")
    if summary["blueprints_ready"] < len(THEMES):
        summary["status"] = "failed"
    elif summary["failed"]:
        summary["status"] = "ok_partial_downloads"
    else:
        summary["status"] = "ok"
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build categorized Roblox UI/UX reference library")
    parser.add_argument("--skip-existing", action="store_true")
    parser.add_argument("--offline", action="store_true", help="Generate local blueprint boards only without downloading")
    parser.add_argument("--strict-downloads", action="store_true", help="Exit non-zero if any remote reference fails")
    args = parser.parse_args(argv)
    res = build_all(skip_existing=args.skip_existing, offline=args.offline)
    print(json.dumps(res, indent=2))
    if res["blueprints_ready"] < len(THEMES):
        return 1
    if args.strict_downloads and res["failed"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
