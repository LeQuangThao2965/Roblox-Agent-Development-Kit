"""Audit release files, the Git index, and Git history without printing matches."""

from __future__ import annotations

import argparse
from datetime import datetime
import json
import re
import subprocess
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

RADK_ROOT = Path(__file__).resolve().parent.parent

PATTERNS = {
    "github_token": r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})",
    "google_key": r"\bAIza[A-Za-z0-9_-]{30,}",
    "openai_key": r"\bsk-(?:proj-|svcacct-)?[A-Za-z0-9_-]{20,}",
    "aws_key": r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b",
    "gitlab_token": r"\bglpat-[A-Za-z0-9_-]{20,}",
    "slack_token": r"\bxox[baprs]-[A-Za-z0-9-]{20,}",
    "roblox_session_cookie": r"_\|WARNING:-DO-NOT-SHARE-THIS",
    "private_key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "url_credentials": r"(?i)\b(?:https?|socks5)://[^/\s:@]+:[^/\s@]+@",
    "literal_credential": r"(?i)\b(?:client_secret|api_key|api_token|access_token|password)[\"']?\s*[:=]\s*[\"'][A-Z0-9_+/=-]{16,}[\"']",
    "local_home_path": r"(?i)\b[A-Z]:[/\\]+(?:Users|Documents and Settings)[/\\]+[^<>/\\\s\"']+|/(?:home|Users)/[^<>/\s\"']+",
    "studio_session_id": r"(?i)\bstudio[_ ]?id\s*[:=]\s*[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\b",
    "roblox_identifier": (
        r"(?i)\b(?:PlaceId|UniverseId|CreatorId|UserId)\s*[\"']?\s*[:=]\s*[\"']?[1-9]\d{4,}\b"
        r"|roblox\.com/(?:games|users)/[1-9]\d+\b|rbxassetid://[1-9]\d+\b"
    ),
}
CHECKS = {name: re.compile(pattern) for name, pattern in PATTERNS.items()}
PERSONAL_EMAIL = re.compile(r"(?i)(?:author|committer|tagger) [^\r\n]*<([^<>\s]+@[^<>\s]+)>")
MEDIA = {
    ".7z", ".avi", ".blend", ".bz2", ".fbx", ".gif", ".glb", ".gltf", ".gz", ".jpeg",
    ".jpg", ".mov", ".mp4", ".pdf", ".png", ".rar", ".rbxl", ".tar", ".tiff", ".webm",
    ".webp", ".zip",
}


def _git(root: Path, *args: str, input_bytes: bytes | None = None) -> bytes:
    return subprocess.run(
        ["git", *args], cwd=root, input=input_bytes, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, check=True,
    ).stdout


def _resolve_git_root(root: Path) -> Path:
    top = Path(_git(root, "rev-parse", "--show-toplevel").decode().strip()).resolve()
    if root != top and not root.is_relative_to(top):
        raise ValueError("Expected a path inside a Git worktree")
    return top


def _decode(raw: bytes) -> str:
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        return raw.decode("utf-16")
    if b"\0" in raw:
        raise UnicodeError("Binary input")
    return raw.decode("utf-8-sig")


def _text_issues(text: str, private_terms: tuple[str, ...]) -> set[str]:
    issues = {name for name, check in CHECKS.items() if check.search(text)}
    if any(term.casefold() in text.casefold() for term in private_terms):
        issues.add("private_marker")
    return issues


def _content_issues(name: str, data: bytes, private_terms: tuple[str, ...]) -> set[str]:
    if Path(name).suffix.casefold() in MEDIA:
        return {"media_or_archive_requires_review"}
    try:
        return _text_issues(_decode(data), private_terms)
    except UnicodeError:
        return {"binary_requires_review"}


def _names(data: bytes) -> list[str]:
    return [name.decode("utf-8", "surrogateescape") for name in data.split(b"\0") if name]


class ReleaseAudit:
    def __init__(self, root: Path, private_terms: tuple[str, ...] = ()):
        self.root = root.resolve()
        self.private_terms = tuple(term for term in private_terms if term)
        self.findings: set[tuple[str, str, str]] = set()
        self.counts = {"worktree": 0, "index": 0, "commits": 0}
        self.blob_checks: dict[tuple[str, str], set[str]] = {}

    def report(self, scope: str, name: str, issues: set[str]) -> None:
        name_issues = _text_issues(name, self.private_terms)
        label = "<redacted path>" if name_issues else name
        self.findings.update((scope, label, issue) for issue in issues | name_issues)

    def source_files(self):
        names = sorted(set(_names(_git(
            self.root, "ls-files", "-z", "--cached", "--others", "--exclude-standard",
        ))))
        for name in names:
            path = self.root / name
            try:
                if path.is_symlink() or not path.resolve().is_relative_to(self.root):
                    self.report("worktree", name, {"symlink_or_external_path"})
                    continue
                if not path.exists():
                    continue
                if not path.is_file():
                    self.report("worktree", name, {"expected_regular_file"})
                    continue
                data = path.read_bytes()
            except OSError:
                self.report("worktree", name, {"unreadable_file"})
                continue
            self.counts["worktree"] += 1
            self.report("worktree", name, _content_issues(name, data, self.private_terms))
            yield name, data

    def audit_blob(self, scope: str, name: str, mode: str, oid: str) -> None:
        if mode not in {"100644", "100755"}:
            self.report(scope, name, {"non_regular_git_entry"})
            return
        key = (oid, Path(name).suffix.casefold())
        if key not in self.blob_checks:
            self.blob_checks[key] = _content_issues(
                name, _git(self.root, "cat-file", "blob", oid), self.private_terms,
            )
        self.report(scope, name, self.blob_checks[key])

    def audit_index(self) -> None:
        entries = _names(_git(self.root, "ls-files", "--stage", "-z"))
        tracked = []
        for entry in entries:
            meta, name = entry.split("\t", 1)
            mode, oid, _stage = meta.split()
            tracked.append(name)
            self.counts["index"] += 1
            self.audit_blob("index", name, mode, oid)
        if tracked:
            try:
                ignored = _git(
                    self.root, "check-ignore", "--no-index", "-z", "--stdin",
                    input_bytes=("\0".join(tracked) + "\0").encode("utf-8", "surrogateescape"),
                )
            except subprocess.CalledProcessError as exc:
                if exc.returncode != 1:
                    raise
                ignored = b""
            for name in _names(ignored):
                self.report("index", name, {"locally_ignored_file_is_tracked"})

    def audit_history(self) -> None:
        commits = _git(self.root, "rev-list", "--all", "--reflog").decode("ascii").splitlines()
        for oid in commits:
            self.counts["commits"] += 1
            raw = _git(self.root, "cat-file", "commit", oid).decode("utf-8", "replace")
            issues = _text_issues(raw, self.private_terms)
            if any(not email.endswith("@users.noreply.github.com") for email in PERSONAL_EMAIL.findall(raw)):
                issues.add("commit_email_requires_review")
            self.report("history", "<commit metadata>", issues)
            for entry in _names(_git(self.root, "ls-tree", "-r", "-z", oid)):
                meta, name = entry.split("\t", 1)
                mode, _kind, blob = meta.split()
                self.audit_blob("history", name, mode, blob)

    def result(self) -> dict:
        return {
            "ok": not self.findings,
            "scanned_files": self.counts["worktree"],
            "scope_counts": self.counts,
            "findings": [
                {"scope": scope, "file": name, "issue": issue}
                for scope, name, issue in sorted(self.findings)
            ],
        }


def scan_repo(root: Path = RADK_ROOT, private_terms: tuple[str, ...] = ()) -> dict:
    try:
        git_root = _resolve_git_root(root.resolve())
    except (OSError, subprocess.CalledProcessError, ValueError):
        audit = ReleaseAudit(root, private_terms)
        audit.report("git", "<repository>", {"git_audit_incomplete"})
        return audit.result()
    audit = ReleaseAudit(git_root, private_terms)
    try:
        for _ in audit.source_files():
            pass
        audit.audit_index()
        audit.audit_history()
    except (OSError, subprocess.CalledProcessError, ValueError):
        audit.report("git", "<repository>", {"git_audit_incomplete"})
    return audit.result()


def backup_source(root: Path, output_dir: Path, private_terms: tuple[str, ...] = ()) -> Path:
    git_root = _resolve_git_root(root.resolve())
    audit = ReleaseAudit(git_root, private_terms)
    audit.audit_index()
    files = list(audit.source_files())
    if audit.findings:
        raise ValueError("Source audit found release issues. Run security_scan.py for categories and files.")
    output_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    destination = output_dir / f"radk_backup_{stamp}.zip"
    with ZipFile(destination, "x", compression=ZIP_DEFLATED) as archive:
        for name, data in files:
            archive.writestr(name, data)
    return destination


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private-terms-file", type=Path, help="Local file with one private marker per line")
    parser.add_argument("--backup", type=Path, metavar="OUTPUT_DIR", help="Create an audited source-only ZIP")
    args = parser.parse_args()
    terms: tuple[str, ...] = ()
    if args.private_terms_file:
        try:
            terms = tuple(args.private_terms_file.read_text(encoding="utf-8-sig").splitlines())
        except (OSError, UnicodeError):
            parser.exit(1, "[RADK] Could not read the private marker list as UTF-8.\n")
    if args.backup:
        try:
            destination = backup_source(RADK_ROOT, args.backup, terms)
        except ValueError as exc:
            parser.exit(1, f"[RADK] {exc}\n")
        except (OSError, subprocess.CalledProcessError):
            parser.exit(1, "[RADK] Could not read the Git worktree or create the backup.\n")
        print(f"[RADK] Created audited source backup: {destination}")
        return 0
    result = scan_repo(private_terms=terms)
    print(json.dumps(result, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
