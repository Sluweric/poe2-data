#!/usr/bin/env python3
"""Compare normalized data between two git revisions and write a changelog.

  python3 -I scripts/diff.py <old-rev> [new-rev|WORKTREE] > changelog/<patch>.md

Entities are matched by their id field (name for uniques/gems). Reports added, removed and changed
entities per file, with the fields that changed.
"""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = {"data/tree/nodes.jsonl": "id", "data/skills/actives.jsonl": "name", "data/skills/supports.jsonl": "name",
         "data/items/bases.jsonl": "id", "data/items/currency.jsonl": "id", "data/mods/mods.jsonl": "id",
         "data/uniques/uniques.jsonl": "name", "data/items/socketables.jsonl": "id", "data/items/essences.jsonl": "id"}
IGNORE = {"xy", "links", "traded_on_ninja"}


def load(rev, path, key):
    if rev == "WORKTREE":
        p = ROOT / path
        txt = p.read_text(encoding="utf-8") if p.exists() else ""
    else:
        r = subprocess.run(["git", "-C", str(ROOT), "show", f"{rev}:{path}"], capture_output=True, text=True)
        txt = r.stdout if r.returncode == 0 else ""
    out = {}
    for line in txt.splitlines():
        if line.strip():
            o = json.loads(line); out[str(o.get(key))] = o
    return out


def main():
    old = sys.argv[1]; new = sys.argv[2] if len(sys.argv) > 2 else "WORKTREE"
    print(f"# Data changes {old} -> {new}\n")
    for path, key in FILES.items():
        a, b = load(old, path, key), load(new, path, key)
        added = sorted(set(b) - set(a)); removed = sorted(set(a) - set(b))
        changed = []
        for k in sorted(set(a) & set(b)):
            fields = [f for f in set(a[k]) | set(b[k]) if f not in IGNORE and a[k].get(f) != b[k].get(f)]
            if fields:
                changed.append((k, sorted(fields)))
        print(f"## {path}\n\nadded {len(added)}, removed {len(removed)}, changed {len(changed)}\n")
        label = lambda d, k: d[k].get("name") or k  # noqa: E731
        for k in added[:300]:
            print(f"- added: {label(b, k)}")
        for k in removed[:300]:
            print(f"- removed: {label(a, k)}")
        for k, f in changed[:300]:
            print(f"- changed: {label(b, k)} ({', '.join(f)})")
        print()


if __name__ == "__main__":
    main()
