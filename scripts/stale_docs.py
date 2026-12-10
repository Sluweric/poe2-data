#!/usr/bin/env python3
"""List guidance docs that were last verified against an older patch than VERSION,
and which data files they cite. Re-verify those docs after an update, then bump verified_patch."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
version = (ROOT / "VERSION").read_text().split()[0]
major = ".".join(version.split(".")[:2])
for doc in sorted((ROOT / "docs").rglob("*.md")):
    txt = doc.read_text(encoding="utf-8")
    m = re.search(r"^verified_patch:\s*(.+)$", txt, re.M)
    vp = m.group(1) if m else "missing"
    if major not in vp:
        cites = sorted(set(re.findall(r"data/[\w/.\-*<>]+", txt)))
        print(f"STALE {doc.relative_to(ROOT)} (verified: {vp}; data now {version})")
        for c in cites[:8]:
            print(f"      cites {c}")
