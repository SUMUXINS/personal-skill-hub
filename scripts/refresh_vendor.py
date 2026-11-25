#!/usr/bin/env python3
"""Opt-in upstream refresh. No automatic changes; --apply is required."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "manifest.json"
HEAD_API = "https://api.github.com/repos/inference-sh/skills/commits/main"
PATH = "tools/llm/web-search/SKILL.md"


def request_bytes(url: str) -> bytes:
    req = Request(url, headers={"User-Agent": "personal-skill-hub/1.0", "Accept": "application/vnd.github+json"})
    with urlopen(req, timeout=25) as response:
        return response.read()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--apply", action="store_true", help="Write updated upstream file and new pin to manifest")
    args = p.parse_args()
    cfg = json.loads(MANIFEST.read_text(encoding="utf-8"))
    entry = next(e for e in cfg["skills"] if e["name"] == "web-search")
    commit = json.loads(request_bytes(HEAD_API))["sha"]
    if len(commit) != 40:
        raise RuntimeError("Unexpected commit identifier")
    url = f"https://raw.githubusercontent.com/inference-sh/skills/{commit}/{PATH}"
    content = request_bytes(url)
    if not content.startswith(b"---\n") or b"name: web-search" not in content[:3000]:
        raise RuntimeError("Unexpected upstream file; refusing to update")
    digest = hashlib.sha256(content).hexdigest()
    old_commit = entry["source"]["commit"]
    print(f"Pinned: {old_commit}\nUpstream: {commit}\nSHA256: {digest}")
    if old_commit == commit and entry["sha256"] == digest:
        print("No change.")
        return
    if not args.apply:
        print("No files changed. Review upstream changes before running with --apply.")
        return
    target = ROOT / entry["local_path"] / "SKILL.md"
    if target.exists():
        backup = target.with_suffix(".md.backup")
        backup.write_bytes(target.read_bytes())
        print(f"Previous version saved as {backup}; inspect and remove before committing")
    target.write_bytes(content)
    entry["source"]["commit"] = commit
    entry["source"]["git_blob_sha"] = hashlib.sha1((f"blob {len(content)}\0").encode() + content).hexdigest()
    entry["sha256"] = digest
    MANIFEST.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("Updated. Review diff, run verify/doctor, then commit manually.")


if __name__ == "__main__":
    main()
