#!/usr/bin/env python3
"""Package ChatGPT skills-only plugin; does not publish or connect it."""
from pathlib import Path
import json
import re
import zipfile
ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "chatgpt-plugin" / "personal-skill-hub"
DIST = ROOT / "dist" / "personal-skill-hub-chatgpt.zip"

def main():
    meta = json.loads((SOURCE / "plugin.json").read_text(encoding="utf-8"))
    assert meta["$schema"] == "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
    assert meta["name"] == "personal-skill-hub"
    assert re.fullmatch(r"\d+\.\d+\.\d+", meta["version"])
    assert len(meta["extensions"]["com.openai"]["interface"]["shortDescription"]) <= 30
    files = [p for p in SOURCE.rglob("*") if p.is_file()]
    assert files and not any(p.is_symlink() for p in files)
    for skill in SOURCE.glob("skills/*/SKILL.md"):
        s=skill.read_text(encoding="utf-8")
        assert s.startswith("---\n") and f"name: {skill.parent.name}\n" in s and "description:" in s
    DIST.parent.mkdir(exist_ok=True,parents=True)
    with zipfile.ZipFile(DIST, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(files):
            z.write(p, f"{SOURCE.name}/{p.relative_to(SOURCE)}")
    with zipfile.ZipFile(DIST) as z:
        names=z.namelist()
        assert "personal-skill-hub/plugin.json" in names
        assert "personal-skill-hub/skills/web-research/SKILL.md" in names
    print(DIST)

if __name__ == "__main__":
    main()
