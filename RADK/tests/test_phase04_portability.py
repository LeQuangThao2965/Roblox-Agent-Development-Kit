"""Unit & portability tests for RADK Phase 04."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

RADK_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RADK_ROOT / "core"))
sys.path.insert(0, str(RADK_ROOT / "scripts"))

import resilience  # noqa: E402
import security_scan  # noqa: E402


class TestPhase04(unittest.TestCase):
    def test_bounded_retry_caps_and_succeeds(self) -> None:
        calls = {"n": 0}

        def flaky() -> str:
            calls["n"] += 1
            if calls["n"] < 2:
                raise RuntimeError("transient")
            return "ok"

        res = resilience.bounded_retry(flaky, max_retries=2, base_delay=0.01)
        self.assertTrue(res["ok"])
        self.assertEqual(res["attempts"], 2)

        def always_fail() -> None:
            raise RuntimeError("offline")

        fail_res = resilience.bounded_retry(always_fail, max_retries=5, base_delay=0.01)
        self.assertFalse(fail_res["ok"])
        self.assertEqual(fail_res["attempts"], 3)  # capped at 2 retries = 3 attempts

    def test_studio_offline_report_honest(self) -> None:
        rep = resilience.studio_offline_report("MCP disconnected")
        self.assertFalse(rep["ok"])
        self.assertFalse(rep["live_playtest_executed"])
        self.assertTrue(rep["blender_available"])
        self.assertEqual(rep["degraded_mode"], "studio_offline")

    def test_public_git_manifests_and_scripts(self) -> None:
        for rel in (
            "README.md",
            "LICENSE",
            "pyproject.toml",
            "requirements.txt",
            ".gitignore",
            ".agents/AGENTS.md",
            "scripts/install.ps1",
            "scripts/doctor.ps1",
            "scripts/repair.ps1",
            "scripts/update.ps1",
            "scripts/backup.ps1",
            "scripts/uninstall.ps1",
        ):
            self.assertTrue((RADK_ROOT / rel).exists(), f"Missing {rel}")

    def test_security_scan_clean(self) -> None:
        res = security_scan.scan_repo(RADK_ROOT)
        self.assertTrue(res["ok"], f"Security scan findings: {res['findings']}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
