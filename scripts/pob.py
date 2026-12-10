#!/usr/bin/env python3
"""Path of Building PoE2 (headless) helpers. Setup once: bash pob/setup.sh (see docs/pob.md).

  python3 -I scripts/pob.py nodes <Class> "<Skill>" [--level 90] [--gem 20] [--asc <Ascendancy>] [--weapon "<base>"] [--top 40]
        Rank passive nodes by % damage change for that skill, plus life/ES change (PoB's own math).
        Bare character, no gear: attack skills need --weapon (a plain base, e.g. "Gemini Bow").
  python3 -I scripts/pob.py nodes <pob code | file.xml> [--top 40] [--by path|node]
        Same, against an existing build (its gear, skills, config): best next nodes, with the points needed to
        reach each one and the gain of the whole path (path_cost, % per point).
  python3 -I scripts/pob.py stats <pob code | file.xml> [+nodeId ...] [-nodeId ...]
        Calculated stats of a build; with node ids, also the stats after adding/removing those nodes.
  python3 -I scripts/pob.py import <character.json> [--code] > build.xml
        Turn the official character API JSON (api.pathofexile.com/character/poe2/<name>, what PoB downloads)
        into a PoB build (XML, or a share code with --code), using PoB's own importer.
  python3 -I scripts/pob.py make <Class> "<Skill>" <level> <nodeId,...> > build.xml
        Make a bare test build (no gear) with those nodes and the paths to them allocated.
"""
import argparse, base64, json, os, subprocess, sys, tempfile, zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from common import read_jsonl  # noqa: E402


def run(script, *args, raw=False):
    env = dict(os.environ)  # pob/run.sh finds the install (POB_HOME / POB_DIR / LUAJIT)
    r = subprocess.run(["bash", str(ROOT / "pob/run.sh"), script, *args], capture_output=True, text=True, env=env)
    lines = [l for l in r.stdout.splitlines() if l.strip()]
    if raw and lines:
        return "\n".join(lines)
    if not lines:
        sys.exit("PoB produced no output. Is it set up? See docs/pob.md.\n" + r.stderr[-2000:])
    return [json.loads(l) for l in lines]


def to_xml(code_or_path):
    if len(code_or_path) < 300 and Path(code_or_path).exists():
        return Path(code_or_path)
    if code_or_path.startswith("http"):
        sys.exit("Paste the PoB code itself (Export > copy), not a link.")
    data = code_or_path.strip().replace("-", "+").replace("_", "/")
    xml = zlib.decompress(base64.b64decode(data + "=" * (-len(data) % 4)))
    f = tempfile.NamedTemporaryFile("wb", suffix=".xml", delete=False)
    f.write(xml); f.close()
    return Path(f.name)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    if sys.argv[1] == "nodes":
        ap = argparse.ArgumentParser(); ap.add_argument("cmd"); ap.add_argument("cls"); ap.add_argument("skill", nargs="?")
        ap.add_argument("--level", default="90"); ap.add_argument("--gem", default="20")
        ap.add_argument("--asc", default=""); ap.add_argument("--top", type=int, default=40)
        ap.add_argument("--weapon", default="", help="plain weapon base for attack skills, e.g. 'Gemini Bow'")
        ap.add_argument("--by", choices=["path", "node"], default="path")
        a = ap.parse_args()
        build_mode = a.skill is None
        if build_mode:
            rows = run("node_power.lua", str(to_xml(a.cls)))
        else:
            rows = run("node_power.lua", a.cls, a.skill, a.level, a.gem, a.asc, a.weapon)
        head, rows = rows[0], rows[1:]
        stats = {n["id"]: n for n in read_jsonl(ROOT / "data/tree/nodes.jsonl")}
        print(f"{head.get('skill')} on {head.get('class')} {head.get('ascendancy') or ''} lvl {head.get('char_level')}; "
              f"baseline {head['baseline']}; tree {head['tree_version']}")
        if not head.get("gems_loaded"):
            print("WARNING: no main skill found by PoB; check the exact gem name")
        if build_mode and a.by == "path":
            for r in rows:
                r["per_point"] = r.get("path_dps_pct", 0) / max(r.get("path_cost", 1), 1)
            rows.sort(key=lambda r: -r["per_point"])
            print("\n%/pt  path%  pts  kind     node (id): stats")
            for r in [r for r in rows if r["per_point"] > 0][:a.top]:
                st = " | ".join(r.get("stats") or stats.get(r["id"], {}).get("stats", []))
                print(f"{r['per_point']:5.2f} {r['path_dps_pct']:6.1f} {r['path_cost']:4d}  {r['type'][:8]:<8} {r['name']} ({r['id']}): {st}")
        else:
            rows.sort(key=lambda r: -r["dps_pct"])
            print("\n% dmg  kind     node (id): stats")
            for r in [r for r in rows if r["dps_pct"] > 0][:a.top]:
                st = " | ".join(r.get("stats") or stats.get(r["id"], {}).get("stats", []))
                print(f"{r['dps_pct']:6.1f}  {r['type'][:8]:<8} {r['name']} ({r['id']}): {st}")
        print(f"\n{sum(1 for r in rows if r['dps_pct'] > 0)} nodes raise damage, "
              f"{sum(1 for r in rows if r['dps_pct'] < 0)} lower it, "
              f"{sum(1 for r in rows if r['life'] > 0 or r['es'] > 0)} add life or ES")
    elif sys.argv[1] == "stats":
        xml = to_xml(sys.argv[2])
        print(json.dumps(run("build_stats.lua", str(xml), *sys.argv[3:])[0], indent=1))
    elif sys.argv[1] == "import":
        xml = run("import_character.lua", str(Path(sys.argv[2]).resolve()), raw=True)
        if "--code" in sys.argv:
            print(base64.urlsafe_b64encode(zlib.compress(xml.encode("utf-8"))).decode())
        else:
            print(xml)
    elif sys.argv[1] == "make":
        a = sys.argv[2:] + [""] * 4
        print(run("make_build.lua", a[0], a[1], a[2] or "90", a[3], raw=True))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
