#!/usr/bin/env python3
"""Ask Path of Building how it reads every stat line and stat id, so build.py can classify stats with PoB's own
damage rules (mod name, INC/MORE/BASE, Spell/Attack/Projectile flags) instead of guessing from words.

  python3 -I scripts/pob_modparse.py [<label>]      (default: VERSION; needs bash pob/setup.sh)

Writes raw/<label>/pob-generated/stat_map.jsonl (gem and support stat ids -> PoB mods) and modparse.jsonl
(every tree node, unique, mod, base implicit and socketable line in data/ -> PoB mods, plus the part PoB could not
read). Reads the lines from data/, so scripts/update.sh runs build.py, this, then build.py again.
"""
import hashlib, json, re, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from common import read_jsonl  # noqa: E402

label = sys.argv[1] if len(sys.argv) > 1 else (ROOT / "VERSION").read_text().split()[0]
OUT = ROOT / "raw" / label / "pob-generated"
RANGE = re.compile(r"\(\s*(-?[\d.]+)\s*(?:-|to)\s*(-?[\d.]+)\s*\)")


def run(script, *args):
    r = subprocess.run(["bash", str(ROOT / "pob/run.sh"), script, *args], capture_output=True, text=True,
                       stdin=subprocess.DEVNULL, timeout=600)
    rows = [json.loads(l) for l in r.stdout.splitlines() if l.strip()]
    if not rows:
        sys.exit(f"PoB produced nothing for {script} (set up with bash pob/setup.sh). {r.stderr[-500:]}")
    return rows


def lines():
    out = set()
    for n in read_jsonl(ROOT / "data/tree/nodes.jsonl"):
        out.update(n["stats"])
        for v in (n.get("class_variants") or {}).values():
            out.update(v["stats"])
    for u in read_jsonl(ROOT / "data/uniques/uniques.jsonl"):
        out.update(u["implicits"] + u["explicits"])
    for m in read_jsonl(ROOT / "data/mods/mods.jsonl"):
        out.update(x for x in (m["text"] or "").split("\n"))
    for b in read_jsonl(ROOT / "data/items/bases.jsonl"):
        out.update(b.get("implicits") or [])
    for s in read_jsonl(ROOT / "data/items/socketables.jsonl"):
        for v in (s.get("effects") or {}).values():
            out.update(v)
    return sorted(x for x in out if x and x.strip() and "\n" not in x)


def save(name, rows):
    data = ("\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":"), sort_keys=True) for r in rows) + "\n").encode()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_bytes(data)
    entry = {"path": f"pob-generated/{name}", "url": "local Path of Building (pob/*.lua)", "bytes": len(data),
             "sha256": hashlib.sha256(data).hexdigest()}
    for m in [ROOT / "raw" / label / "manifest.json", ROOT / "sources" / f"manifest-{label}.json"]:
        if m.exists():
            d = json.loads(m.read_text())
            d["files"] = [x for x in d["files"] if x["path"] != entry["path"]] + [entry]
            m.write_text(json.dumps(d, indent=1))


def main():
    smap = run("stat_map.lua")
    smap.sort(key=lambda r: (r["stat"], r.get("skill") or ""))
    save("stat_map.jsonl", smap)
    todo = lines()
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
        for line in todo:  # PoB reads one number: use the top of each range
            f.write(RANGE.sub(lambda m: m.group(2), line) + "\n")
    parsed = run("parse_mods.lua", f.name)
    Path(f.name).unlink()
    rows = []
    for line, p in zip(todo, sorted(parsed, key=lambda r: r["i"])):
        row = {"line": line, "mods": p["mods"]}
        if p.get("extra"):
            row["extra"] = p["extra"].strip()
        rows.append(row)
    save("modparse.jsonl", rows)
    full = sum(1 for r in rows if r["mods"] and not r.get("extra"))
    print(f"PoB stat maps: {len(smap)}; lines: {len(rows)}, fully read by PoB: {full} ({100 * full / len(rows):.0f}%)")


if __name__ == "__main__":
    main()
