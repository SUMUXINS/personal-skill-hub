#!/usr/bin/env python3
"""Portable installer and diagnostics for the personal Skill Hub; Python stdlib only."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "manifest.json"
DEFAULT_DEST = Path.home() / ".agents" / "skills"
BACKUP_ROOT = Path.home() / ".personal-skill-hub" / "backups"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fail(message: str) -> None:
    raise RuntimeError(message)


def parse_config() -> dict:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if manifest.get("schema_version") != 1:
        fail("Unsupported manifest schema")
    return manifest


def files_in(path: Path):
    for p in path.rglob("*"):
        if p.is_symlink():
            fail(f"Symlink inside vendored skill rejected: {p}")
        if p.is_file():
            yield p


def validate_skill(entry: dict) -> Path:
    name = entry["name"]
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
        fail(f"Invalid skill name: {name}")
    rel = Path(entry["local_path"])
    if rel.is_absolute() or ".." in rel.parts:
        fail("Skill source must be inside repo")
    source = ROOT / rel
    if not source.resolve().is_relative_to(ROOT.resolve()):
        fail("Skill source escapes repository")
    entrypoint = source / "SKILL.md"
    if not entrypoint.is_file():
        fail(f"Missing {entrypoint}")
    data = entrypoint.read_text(encoding="utf-8")
    if not re.search(r"\A---\n.*?^name:\s*" + re.escape(name) + r"\s*$.*?^description:\s*.+?^---\s*$", data, re.M | re.S):
        fail(f"Invalid SKILL.md frontmatter: {name}")
    current = sha256(entrypoint)
    expected = entry["sha256"]
    if current != expected:
        fail(f"Checksum mismatch {name}: expected {expected}, got {current}. Review changes and update manifest intentionally.")
    list(files_in(source))
    return source


def install(args) -> None:
    manifest = parse_config()
    target_dir = Path(args.dest).expanduser().resolve()
    for entry in manifest["skills"]:
        source = validate_skill(entry)
        dest = target_dir / entry["name"]
        if dest.exists() or dest.is_symlink():
            if dest.is_symlink():
                fail(f"Refusing to overwrite symlink at {dest}. Resolve it manually.")
            if dest.is_dir() and (dest / "SKILL.md").is_file() and sha256(dest / "SKILL.md") == entry["sha256"]:
                print(f"[OK] {entry['name']} already up to date: {dest}")
                continue
        print(f"[PLAN] {source}  =>  {dest}")
        if args.dry_run:
            continue
        target_dir.mkdir(parents=True, exist_ok=True)
        BACKUP_ROOT.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        backup = BACKUP_ROOT / f"{entry['name']}-{stamp}-{os.getpid()}"
        temporary = target_dir / f".{entry['name']}.staging-{os.getpid()}"
        if temporary.exists():
            fail(f"Unexpected temporary path exists: {temporary}")
        shutil.copytree(source, temporary, symlinks=False)
        old_moved = False
        try:
            if dest.exists():
                shutil.move(str(dest), str(backup))
                old_moved = True
                print(f"[BACKUP] {dest} => {backup}")
            os.replace(temporary, dest)
        except Exception:
            if temporary.exists():
                shutil.rmtree(temporary)
            if old_moved and backup.exists() and not dest.exists():
                shutil.move(str(backup), str(dest))
            raise
        print(f"[INSTALLED] {dest}")
    print("Done. Restart Codex if skill selector does not refresh.")


def doctor(args) -> int:
    manifest = parse_config()
    target_dir = Path(args.dest).expanduser().resolve()
    failures = 0
    for entry in manifest["skills"]:
        name = entry["name"]
        try:
            validate_skill(entry)
            print(f"[OK] Repository source: {name}")
        except Exception as exc:
            print(f"[FAIL] Repository source: {exc}")
            failures += 1
            continue
        target = target_dir / name / "SKILL.md"
        if not target.is_file() or sha256(target) != entry["sha256"]:
            print(f"[FAIL] Codex installation missing/outdated: {target}")
            failures += 1
        else:
            print(f"[OK] Codex installation: {target}")
    belt = shutil.which("belt")
    if belt:
        print(f"[OK] belt CLI found: {belt} (login and API access not verified)")
    else:
        print("[WARN] belt CLI missing: web-search calls will fail until installed and logged in")
    gh = shutil.which("gh")
    if gh:
        print(f"[INFO] GitHub CLI found: {gh}")
    else:
        print("[INFO] GitHub CLI not found; required only for creating the private repo with the gh command")
    return 1 if failures else 0


def verify(args) -> int:
    for entry in parse_config()["skills"]:
        validate_skill(entry)
        print(f"[OK] {entry['name']} vendored checksum verified")
    return 0


def main():
    parser = argparse.ArgumentParser(description="Cross-platform personal skill hub")
    parser.add_argument("command", choices=["install", "doctor", "verify"])
    parser.add_argument("--dest", default=str(DEFAULT_DEST), help="Override Codex skill destination")
    parser.add_argument("--dry-run", action="store_true", help="Print plan without writing files")
    args = parser.parse_args()
    try:
        if args.command == "install":
            install(args)
        elif args.command == "doctor":
            sys.exit(doctor(args))
        else:
            sys.exit(verify(args))
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
