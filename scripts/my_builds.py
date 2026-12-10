#!/usr/bin/env python3
"""Track Eric's own builds: recalculate each saved build with Path of Building and show what changed.

Usage:
  python3 -I scripts/my_builds.py add <name> "<PoB code>"   save or replace a build (my-builds/<name>.pob)
  python3 -I scripts/my_builds.py check [<name> ...]         recalculate saved builds, print changes, save results
  python3 -I scripts/my_builds.py next <name>                best next passive nodes for that build (pob.py nodes)

Each build is a PoB code in my-builds/<name>.pob. `check` runs `scripts/pob.py stats` on it and compares the
result with my-builds/<name>.stats.json from the last check, so a patch, hotfix or PoB update that changes the
build's DPS, life or EHP shows up as numbers. Needs Path of Building: `bash pob/setup.sh` once per machine.
"""
import json, re, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "my-builds"
KEYS = ["FullDPS", "CombinedDPS", "TotalDPS", "AverageHit", "Speed", "CritChance", "Life", "EnergyShield", "Mana",
        "Spirit", "Armour", "Evasion", "TotalEHP", "FireResist", "ColdResist", "LightningResist", "ChaosResist"]
THRESHOLD_PCT = 1.0


def pob(*args):
    r = subprocess.run([sys.executable, "-I", str(ROOT / "scripts/pob.py"), *args], cwd=ROOT,
                       capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr.strip() or r.stdout.strip())
    return r.stdout


def valid_name(name):
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", name):
        sys.exit("name: letters, digits, - and _ only")
    return name


def add(name, code):
    DIR.mkdir(exist_ok=True)
    (DIR / f"{valid_name(name)}.pob").write_text(code.strip() + "\n", encoding="utf-8")
    print(f"saved my-builds/{name}.pob; run: python3 -I scripts/my_builds.py check {name}")


def fmt(v):
    return f"{v:,.1f}" if isinstance(v, float) else f"{v:,}" if isinstance(v, int) else str(v)


def check(names):
    files = [DIR / f"{valid_name(n)}.pob" for n in names] if names else sorted(DIR.glob("*.pob"))
    if not files:
        sys.exit("no builds saved yet: python3 -I scripts/my_builds.py add <name> \"<PoB code>\"")
    for f in files:
        name = f.stem
        try:
            now = json.loads(pob("stats", f.read_text(encoding="utf-8").strip()))
        except Exception as e:  # noqa: BLE001
            print(f"== {name}: Path of Building failed: {e}"); continue
        state = DIR / f"{name}.stats.json"
        old = json.loads(state.read_text()) if state.exists() else None
        print(f"== {name}: {now.get('class')} / {now.get('ascendancy')} level {now.get('level')}, "
              f"main skill {now.get('main_skill')}, PoB tree {now.get('tree_version')}")
        base, prev = now.get("base", {}), (old or {}).get("result", {}).get("base", {})
        for k in KEYS:
            if k not in base:
                continue
            line = f"   {k:<16} {fmt(base[k]):>14}"
            if k in prev and isinstance(prev[k], (int, float)) and isinstance(base[k], (int, float)):
                diff = base[k] - prev[k]
                pct = 100 * diff / prev[k] if prev[k] else 0
                if abs(pct) >= THRESHOLD_PCT or (prev[k] == 0 and diff):
                    line += f"   was {fmt(prev[k])} ({pct:+.1f}%)"
            print(line)
        if old:
            print(f"   (compared with the check on {old.get('checked_utc')}, PoB tree {old.get('result', {}).get('tree_version')})")
        state.write_text(json.dumps({"checked_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                                     "result": now}, indent=1) + "\n", encoding="utf-8")


def main():
    a = sys.argv[1:]
    if len(a) == 3 and a[0] == "add":
        add(a[1], a[2])
    elif a and a[0] == "check":
        check(a[1:])
    elif len(a) == 2 and a[0] == "next":
        print(pob("nodes", (DIR / f"{valid_name(a[1])}.pob").read_text(encoding="utf-8").strip(), "--by", "path"))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
