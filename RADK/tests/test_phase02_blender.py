"""Unit & hygiene tests for RADK Phase 02 (radk-blender)."""

from __future__ import annotations

import sys
import subprocess
import unittest
from unittest.mock import MagicMock, patch
from pathlib import Path

RADK_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RADK_ROOT / "core"))
sys.path.insert(0, str(RADK_ROOT / "packages"))

import validate_plugin  # noqa: E402
from radk_blender import blender_runner, glb_verifier, mcp_server, studio_import_verify  # noqa: E402


class TestPhase02(unittest.TestCase):
    def _stage(self, started, stall):
        calls = []

        def launch(cmd, **kwargs):
            env = kwargs["env"]
            child = MagicMock(returncode=0)
            child.__enter__.return_value = child
            calls.append(child)

            def communicate(timeout=None):
                if started:
                    Path(env["RADK_STAGE_STARTED"]).touch()
                if timeout is not None and (stall or len(calls) == 1):
                    raise subprocess.TimeoutExpired(cmd, timeout)
                Path(env["RADK_STAGE_RESULT"]).write_text('{"ok": true}')
                return "RADK_JSON_START{Blender quit}RADK_JSON_END", ""

            child.communicate.side_effect = communicate
            return child

        self.launches = calls
        with patch.object(blender_runner, "find_blender_bin", return_value=Path("blender")), \
             patch.object(subprocess, "Popen", side_effect=launch):
            return blender_runner.run_blender_script(Path("run_stage.py"), ["inspect_fix"])

    def test_retry_only_before_stage_and_ignore_interleaved_logs(self):
        self.assertEqual(self._stage(False, False), {"ok": True})
        self.assertEqual(len(self.launches), 2)
        self.launches[0].kill.assert_called_once()

    def test_no_retry_after_inspection_starts(self):
        with self.assertRaisesRegex(RuntimeError, "inspection/render"):
            self._stage(True, True)
        self.assertEqual(len(self.launches), 1)

    def test_startup_retry_bounded(self):
        with self.assertRaisesRegex(RuntimeError, "startup"):
            self._stage(False, True)
        self.assertEqual(len(self.launches), 2)

    def test_validate_radk_blender_plugin(self) -> None:
        res = validate_plugin.validate_plugin(RADK_ROOT / "plugins" / "radk-blender")
        self.assertTrue(res["ok"], f"Validation errors: {res['errors']}")

    def test_blender_binary_discovery(self) -> None:
        exe = blender_runner.find_blender_bin()
        self.assertTrue(exe.exists())

    def test_mcp_tools_registered(self) -> None:
        names = {t.name for t in mcp_server.mcp._tool_manager.list_tools()}
        expected = {
            "blender_build_asset",
            "blender_render_views",
            "blender_inspect_and_fix",
            "blender_export_roblox",
            "blender_build_studio_scale_check",
            "blender_run_pipeline",
        }
        self.assertTrue(expected.issubset(names))

    def test_glb_verifier_on_crate(self) -> None:
        glb = RADK_ROOT / "evidence" / "phase02-acceptance" / "stylized_crate" / "exports" / "stylized_crate.glb"
        fbx = RADK_ROOT / "evidence" / "phase02-acceptance" / "stylized_crate" / "exports" / "stylized_crate.fbx"
        if glb.exists():
            res = glb_verifier.verify_glb(glb, fbx)
            self.assertTrue(res["ok"], f"GLB errors: {res['errors']}")
            self.assertLessEqual(res["total_tris"], 10_000)

    def test_public_git_hygiene(self) -> None:
        for folder in (RADK_ROOT / "core", RADK_ROOT / "packages", RADK_ROOT / "plugins", RADK_ROOT / "scripts"):
            for p in folder.rglob("*"):
                if "node_modules" in p.parts or p.name in {"validate_plugin.py", "doctor.ps1"}:
                    continue
                if p.is_file() and p.suffix in {".py", ".ps1", ".md", ".json", ".lua"}:
                    txt = p.read_text(encoding="utf-8", errors="ignore")
                    self.assertNotIn("ropilot", txt.lower(), f"Unexpected Studio tool dependency in {p}")
        for p in (RADK_ROOT / "packages" / "radk_blender").rglob("*.py"):
            self.assertNotIn("radk_allow_overlap", p.read_text(encoding="utf-8"), f"Blanket overlap exemption in {p}")

    def test_e2e_pipeline_results_pass(self) -> None:
        import json
        for preset in ("stylized_crate", "stylized_street_lamp"):
            res_path = RADK_ROOT / "evidence" / "phase02-acceptance" / preset / "pipeline_result.json"
            if res_path.exists():
                data = json.loads(res_path.read_text(encoding="utf-8"))
                self.assertEqual(data["status"], "PASS")
                self.assertGreater(len(data["qa"]["before_defects"]), 0)
                self.assertEqual(data["qa"]["after_defects"], [])

    def test_studio_scale_check_with_blocky_rig(self) -> None:
        metrics = studio_import_verify.compute_avatar_scale_metrics([4.0, 10.0, 2.0])
        self.assertEqual(metrics["rig_type"], "Blocky_2012_R6")
        self.assertEqual(metrics["rig_reference_studs"], [4.0, 5.0, 1.0])
        self.assertEqual(metrics["height_vs_rig"], 2.0)

        glb = RADK_ROOT / "evidence" / "phase02-acceptance" / "stylized_crate" / "exports" / "stylized_crate.glb"
        if glb.exists():
            info = glb_verifier.verify_glb(glb)
            self.assertIn("avatar_scale", info)
            self.assertEqual(info["avatar_scale"]["rig_studs"], [4.0, 5.0, 1.0])

            luau = studio_import_verify.build_studio_verify_luau(glb)
            self.assertIn("CreateHumanoidModelFromDescriptionAsync", luau)
            self.assertIn("Enum.HumanoidRigType.R6", luau)
            self.assertIn("RADK_BlockyScaleRig_2012", luau)
            self.assertIn("cameraFraming", luau)
            self.assertNotIn("PlaceId == 0", luau)
            self.assertIn("ChangeHistoryService:SetWaypoint", luau)

            cleanup = studio_import_verify.build_studio_cleanup_luau("stylized_crate")
            self.assertIn("RADK_BlockyScaleRig_2012", cleanup)
            self.assertIn("RADK_ImportVerify_stylized_crate", cleanup)


if __name__ == "__main__":
    unittest.main(verbosity=2)
