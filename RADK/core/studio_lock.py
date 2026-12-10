"""Atomic per-studio_id concurrency lock manager for RADK."""

from __future__ import annotations

import argparse
import ctypes
import json
import os
import sys
import time
from pathlib import Path
from typing import Any

DEFAULT_LOCKS_DIR = Path(os.environ.get("RADK_ROOT", Path(__file__).resolve().parent.parent)) / "runtime" / "locks"


def _is_pid_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    if os.name == "nt":
        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
        handle = ctypes.windll.kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
        if handle:
            ctypes.windll.kernel32.CloseHandle(handle)
            return True
        return False
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def _lock_path(locks_dir: Path, studio_id: str) -> Path:
    safe_id = "".join(c if c.isalnum() or c in "-_." else "_" for c in studio_id)
    return locks_dir / f"{safe_id}.lock.json"


def _read_lock(path: Path) -> dict[str, Any] | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def _write_atomic_new(path: Path, payload: dict[str, Any]) -> bool:
    data = json.dumps(payload, indent=2).encode("utf-8")
    try:
        fd = os.open(str(path), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
    except FileExistsError:
        return False
    try:
        os.write(fd, data)
    finally:
        os.close(fd)
    return True


def _write_replace(path: Path, payload: dict[str, Any]) -> None:
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    os.replace(tmp, path)


def _is_stale(lock_data: dict[str, Any], now: float) -> bool:
    expires_at = float(lock_data.get("expires_at", 0))
    if now > expires_at:
        return True
    mode = lock_data.get("mode", "call")
    pid = int(lock_data.get("pid", 0))
    if mode == "call" and pid > 0 and not _is_pid_alive(pid):
        return True
    return False


def acquire_lock(
    locks_dir: Path,
    studio_id: str,
    owner: str,
    mode: str = "call",
    ttl: float = 120.0,
    timeout: float = 0.0,
    tool_name: str = "",
    pid: int = 0,
) -> dict[str, Any]:
    locks_dir.mkdir(parents=True, exist_ok=True)
    path = _lock_path(locks_dir, studio_id)
    deadline = time.time() + max(0.0, timeout)

    while True:
        now = time.time()
        payload = {
            "studio_id": studio_id,
            "owner": owner,
            "pid": pid,
            "mode": mode,
            "acquired_at": now,
            "expires_at": now + ttl,
            "tool_name": tool_name,
        }
        if _write_atomic_new(path, payload):
            return {"ok": True, "status": "acquired", "lock": payload}

        existing = _read_lock(path)
        if existing is None:
            try:
                path.unlink(missing_ok=True)
            except OSError:
                pass
            continue

        if existing.get("owner") == owner:
            new_mode = "playtest" if (existing.get("mode") == "playtest" or mode == "playtest") else mode
            existing["mode"] = new_mode
            existing["expires_at"] = now + ttl
            if pid > 0:
                existing["pid"] = pid
            if tool_name:
                existing["tool_name"] = tool_name
            _write_replace(path, existing)
            return {"ok": True, "status": "renewed", "lock": existing}

        if _is_stale(existing, now):
            try:
                path.unlink(missing_ok=True)
            except OSError:
                pass
            continue

        if time.time() >= deadline:
            return {"ok": False, "status": "locked", "holder": existing}
        time.sleep(0.1)


def release_lock(locks_dir: Path, studio_id: str, owner: str, force: bool = False) -> dict[str, Any]:
    path = _lock_path(locks_dir, studio_id)
    if not path.exists():
        return {"ok": True, "status": "not_locked"}
    existing = _read_lock(path)
    if existing and not force and existing.get("owner") != owner:
        return {"ok": False, "status": "not_owner", "holder": existing}
    try:
        path.unlink(missing_ok=True)
    except OSError as exc:
        return {"ok": False, "status": "error", "error": str(exc)}
    return {"ok": True, "status": "released", "studio_id": studio_id}


def release_owner(locks_dir: Path, owner: str) -> dict[str, Any]:
    released: list[str] = []
    if not locks_dir.exists():
        return {"ok": True, "released": released}
    for path in locks_dir.glob("*.lock.json"):
        data = _read_lock(path)
        if data and data.get("owner") == owner:
            try:
                path.unlink(missing_ok=True)
                released.append(data.get("studio_id", path.stem))
            except OSError:
                pass
    return {"ok": True, "released": released}


def status_locks(locks_dir: Path, studio_id: str | None = None) -> dict[str, Any]:
    locks: list[dict[str, Any]] = []
    now = time.time()
    if locks_dir.exists():
        files = [_lock_path(locks_dir, studio_id)] if studio_id else sorted(locks_dir.glob("*.lock.json"))
        for path in files:
            if not path.exists():
                continue
            data = _read_lock(path)
            if data:
                data["stale"] = _is_stale(data, now)
                locks.append(data)
    return {"ok": True, "locks": locks}


def recover_locks(locks_dir: Path, studio_id: str | None = None) -> dict[str, Any]:
    recovered: list[str] = []
    now = time.time()
    if locks_dir.exists():
        files = [_lock_path(locks_dir, studio_id)] if studio_id else sorted(locks_dir.glob("*.lock.json"))
        for path in files:
            if not path.exists():
                continue
            data = _read_lock(path)
            if data is None or _is_stale(data, now):
                try:
                    path.unlink(missing_ok=True)
                    recovered.append(data.get("studio_id", path.stem) if data else path.stem)
                except OSError:
                    pass
    return {"ok": True, "recovered": recovered}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="RADK Studio concurrency lock manager")
    parser.add_argument("--locks-dir", type=Path, default=DEFAULT_LOCKS_DIR)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_acq = sub.add_parser("acquire")
    p_acq.add_argument("--studio-id", required=True)
    p_acq.add_argument("--owner", required=True)
    p_acq.add_argument("--mode", choices=["call", "playtest"], default="call")
    p_acq.add_argument("--ttl", type=float, default=120.0)
    p_acq.add_argument("--timeout", type=float, default=0.0)
    p_acq.add_argument("--tool-name", default="")
    p_acq.add_argument("--pid", type=int, default=0)

    p_rel = sub.add_parser("release")
    p_rel.add_argument("--studio-id", required=True)
    p_rel.add_argument("--owner", required=True)
    p_rel.add_argument("--force", action="store_true")

    p_relown = sub.add_parser("release-owner")
    p_relown.add_argument("--owner", required=True)

    p_stat = sub.add_parser("status")
    p_stat.add_argument("--studio-id")

    p_rec = sub.add_parser("recover")
    p_rec.add_argument("--studio-id")

    args = parser.parse_args(argv)
    if args.cmd == "acquire":
        res = acquire_lock(args.locks_dir, args.studio_id, args.owner, args.mode, args.ttl, args.timeout, args.tool_name, args.pid)
    elif args.cmd == "release":
        res = release_lock(args.locks_dir, args.studio_id, args.owner, args.force)
    elif args.cmd == "release-owner":
        res = release_owner(args.locks_dir, args.owner)
    elif args.cmd == "status":
        res = status_locks(args.locks_dir, args.studio_id)
    else:
        res = recover_locks(args.locks_dir, args.studio_id)

    print(json.dumps(res))
    return 0 if res.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
