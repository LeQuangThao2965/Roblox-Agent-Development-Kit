"""Unit & hygiene tests for RADK Phase 03 (radk-viewer)."""

from __future__ import annotations

import sys
import json
import tempfile
import unittest
from pathlib import Path

RADK_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RADK_ROOT / "core"))
sys.path.insert(0, str(RADK_ROOT / "packages"))

import validate_plugin  # noqa: E402
from radk_viewer import evidence_index, mcp_server  # noqa: E402


class TestPhase03(unittest.TestCase):
    def test_validate_radk_viewer_plugin(self) -> None:
        res = validate_plugin.validate_plugin(RADK_ROOT / "plugins" / "radk-viewer")
        self.assertTrue(res["ok"], f"Validation errors: {res['errors']}")

    def test_ui_bundle_exists_and_under_limit(self) -> None:
        html_path = mcp_server.UI_HTML_PATH
        self.assertTrue(html_path.exists(), f"Missing {html_path}")
        size = html_path.stat().st_size
        self.assertGreater(size, 100_000)
        self.assertLess(size, 10 * 1024 * 1024)

    def test_mcp_app_resource_and_tools(self) -> None:
        html = mcp_server.app_html()
        self.assertIn("RADK Interactive Viewer", html)
        names = {t.name for t in mcp_server.mcp._tool_manager.list_tools()}
        expected = {
            "viewer_open_studio",
            "viewer_preview_asset",
            "viewer_compare",
            "viewer_playtest_report",
            "viewer_list_evidence",
            "viewer_load_blob",
        }
        self.assertTrue(expected.issubset(names))

    def test_evidence_index_and_blob_security(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            asset = root / "evidence" / "build" / "crate"
            (asset / "exports").mkdir(parents=True)
            source = asset / "exports" / "crate.glb"
            source.write_bytes(b"glTF")
            (asset / "pipeline_result.json").write_text(json.dumps({
                "preset": "crate", "exports": {"glb_path": "/previous/exports/crate.glb"},
            }), encoding="utf-8")
            playtest = root / "evidence" / "test"
            playtest.mkdir()
            result = playtest / "result.json"
            result.write_text('{"passed": true}', encoding="utf-8")
            idx = evidence_index.list_evidence(root)
            self.assertEqual(Path(idx["assets"][0]["glb_path"]), source)
            self.assertTrue(idx["playtests"][0]["result"]["passed"])
            self.assertEqual(evidence_index.load_safe_blob(str(source), root)["mime"], "model/gltf-binary")
            for denied in (result, root / "private.png"):
                with self.assertRaises(PermissionError):
                    evidence_index.load_safe_blob(str(denied), root)

    def test_public_git_hygiene_phase03(self) -> None:
        for p in (RADK_ROOT / "packages" / "radk_viewer").rglob("*"):
            if "node_modules" in p.parts:
                continue
            if p.is_file() and p.suffix in {".py", ".ts", ".mjs", ".css", ".json"}:
                txt = p.read_text(encoding="utf-8", errors="ignore").lower()
                self.assertNotIn("ropilot", txt, f"Forbidden ropilot ref in {p}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
