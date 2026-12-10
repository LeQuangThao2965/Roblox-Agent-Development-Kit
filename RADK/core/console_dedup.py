"""Bounded console log deduplicator for RADK."""

from __future__ import annotations

import argparse
import json
import sys
from collections import OrderedDict
from pathlib import Path
from typing import Any


def classify_level(line: str) -> str:
    lower = line.lower()
    if "error" in lower or "exception" in lower or "traceback" in lower or "[err]" in lower:
        return "Error"
    if "warn" in lower or "warning" in lower:
        return "Warn"
    return "Info"


def deduplicate_console(raw_text: str, max_lines: int = 50) -> dict[str, Any]:
    raw_lines = [ln.strip() for ln in raw_text.splitlines() if ln.strip()]
    counts: OrderedDict[str, int] = OrderedDict()
    for ln in raw_lines:
        counts[ln] = counts.get(ln, 0) + 1

    entries: list[dict[str, Any]] = []
    error_count = 0
    warn_count = 0
    for text, count in counts.items():
        level = classify_level(text)
        if level == "Error":
            error_count += count
        elif level == "Warn":
            warn_count += count
        formatted = f"{text} (x{count})" if count > 1 else text
        entries.append({"level": level, "count": count, "text": formatted})

    priority = {"Error": 0, "Warn": 1, "Info": 2}
    entries.sort(key=lambda item: priority[item["level"]])

    truncated = len(entries) > max_lines
    bounded = entries[:max_lines]

    return {
        "raw_lines": len(raw_lines),
        "unique_lines": len(counts),
        "error_count": error_count,
        "warn_count": warn_count,
        "truncated": truncated,
        "lines": bounded,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Deduplicate and bound Roblox Studio console output")
    parser.add_argument("--input", type=Path, help="Optional input text file (defaults to stdin)")
    parser.add_argument("--max-lines", type=int, default=50)
    args = parser.parse_args(argv)

    raw_text = args.input.read_text(encoding="utf-8", errors="replace") if args.input else sys.stdin.read()
    result = deduplicate_console(raw_text, max_lines=args.max_lines)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
