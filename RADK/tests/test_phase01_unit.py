"""Deterministic unit tests for RADK Phase 01 core engines & hooks."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

RADK_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RADK_ROOT / "core"))
sys.path.insert(0, str(RADK_ROOT / "plugins" / "radk-core" / "hooks"))

import console_dedup  # noqa: E402
import studio_lock  # noqa: E402
import studio_lock_hook  # noqa: E402
import validate_plugin  # noqa: E402


class TestPhase01(unittest.TestCase):
    def test_validate_radk_core(self) -> None:
        res = validate_plugin.validate_plugin(RADK_ROOT / "plugins" / "radk-core")
        self.assertTrue(res["ok"], f"Validation errors: {res['errors']}")

    def test_lock_mutual_exclusion_timeout_and_recovery(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            locks = Path(tmp)
            a = studio_lock.acquire_lock(locks, "studio-test", "owner-A", mode="playtest", ttl=30)
            self.assertTrue(a["ok"])

            b = studio_lock.acquire_lock(locks, "studio-test", "owner-B", mode="call", timeout=0.3)
            self.assertFalse(b["ok"])
            self.assertEqual(b["status"], "locked")

            # Same owner re-entrancy
            a2 = studio_lock.acquire_lock(locks, "studio-test", "owner-A", mode="call", ttl=30)
            self.assertTrue(a2["ok"])
            self.assertEqual(a2["status"], "renewed")
            self.assertEqual(a2["lock"]["mode"], "playtest")

            rel = studio_lock.release_lock(locks, "studio-test", "owner-A")
            self.assertTrue(rel["ok"])

            # Stale expired lock recovery
            exp = studio_lock.acquire_lock(locks, "studio-test", "owner-dead", mode="playtest", ttl=-1)
            self.assertTrue(exp["ok"])
            rec = studio_lock.recover_locks(locks, "studio-test")
            self.assertIn("studio-test", rec["recovered"])

            # Cross-process call lock with pid=0 must remain held until released or TTL-expired
            c1 = studio_lock.acquire_lock(locks, "studio-call", "cli-A", mode="call", ttl=30, pid=0)
            self.assertTrue(c1["ok"])
            c2 = studio_lock.acquire_lock(locks, "studio-call", "cli-B", mode="call", timeout=0.2, pid=0)
            self.assertFalse(c2["ok"])
            self.assertEqual(c2["status"], "locked")
            studio_lock.release_lock(locks, "studio-call", "cli-A")

            # Dead explicit PID on call lock is immediately recovered
            dead = studio_lock.acquire_lock(locks, "studio-dead", "dead-worker", mode="call", ttl=60, pid=999999)
            self.assertTrue(dead["ok"])
            rec_dead = studio_lock.recover_locks(locks, "studio-dead")
            self.assertIn("studio-dead", rec_dead["recovered"])

    def test_hook_contract_and_cancellation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            locks = Path(tmp)
            # Read-only tool allowed
            ro = studio_lock_hook.handle_payload(
                {
                    "hookEventName": "PreToolUse",
                    "conversationId": "conv-1",
                    "toolCall": {"name": "call_mcp_tool", "args": {"ServerName": "Roblox_Studio", "ToolName": "get_studio_state", "Arguments": {"studio_id": "s1"}}},
                },
                locks_dir=locks,
            )
            self.assertEqual(ro["decision"], "allow")

            # Mutating tool acquires lock
            m1 = studio_lock_hook.handle_payload(
                {
                    "hookEventName": "PreToolUse",
                    "conversationId": "conv-1",
                    "toolCall": {"name": "call_mcp_tool", "args": {"ServerName": "Roblox_Studio", "ToolName": "start_stop_play", "Arguments": {"studio_id": "s1", "is_start": True}}},
                },
                locks_dir=locks,
            )
            self.assertEqual(m1["decision"], "allow")

            # Second conversation denied
            m2 = studio_lock_hook.handle_payload(
                {
                    "hookEventName": "PreToolUse",
                    "conversationId": "conv-2",
                    "toolCall": {"name": "call_mcp_tool", "args": {"ServerName": "Roblox_Studio", "ToolName": "execute_luau", "Arguments": {"studio_id": "s1"}}},
                },
                locks_dir=locks,
            )
            self.assertEqual(m2["decision"], "deny")

            # Stop hook releases owner lock on cancellation
            st = studio_lock_hook.handle_payload({"hookEventName": "Stop", "conversationId": "conv-1"}, locks_dir=locks)
            self.assertEqual(st["decision"], "allow")
            self.assertEqual(studio_lock.status_locks(locks, "s1")["locks"], [])

            # camelCase hook payload support
            cc = studio_lock_hook.handle_payload(
                {
                    "hookEventName": "PreToolUse",
                    "conversationId": "conv-camel",
                    "toolCall": {"name": "mcp_tool", "args": {"serverName": "Roblox_Studio", "toolName": "execute_luau", "arguments": {"studio_id": "s-camel"}}},
                },
                locks_dir=locks,
            )
            self.assertEqual(cc["decision"], "allow")
            studio_lock_hook.handle_payload({"hookEventName": "Stop", "conversationId": "conv-camel"}, locks_dir=locks)
            self.assertEqual(studio_lock.status_locks(locks, "s-camel")["locks"], [])

    def test_console_dedup_bounded(self) -> None:
        lines = ["Info heartbeat"] * 40 + ["Warning: slow frame"] * 10 + ["Error: nil value"] * 5
        for i in range(65):
            lines.append(f"Info unique_{i}")
        res = console_dedup.deduplicate_console("\n".join(lines), max_lines=50)
        self.assertEqual(res["raw_lines"], 120)
        self.assertEqual(res["error_count"], 5)
        self.assertEqual(res["warn_count"], 10)
        self.assertTrue(res["truncated"])
        self.assertEqual(len(res["lines"]), 50)
        self.assertEqual(res["lines"][0]["level"], "Error")
        self.assertEqual(res["lines"][1]["level"], "Warn")


if __name__ == "__main__":
    unittest.main(verbosity=2)
