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
  python3 -I scripts/pob.py value <pob code | file.xml> [--top 25]
        What each part of a build is worth: every allocated passive (DPS/EHP lost without it, main tree or weapon
        set, leaf or path node), every equipped item, Spirit reserved per skill, points spent, requirement checks.
  python3 -I scripts/pob.py swap <pob code | file.xml> <items.txt>
        DPS/EHP/resistances/attributes with each candidate item in its slot (format: pob/build_value.lua).
  python3 -I scripts/pob.py respec <pob code | file.xml> [--refund id,id] [--points N] [--ehp-weight W]
                                   [--ms-weight M] [--move-use-weight U] [--mode main|ws1|ws2] [--out new.xml]
        Refund nodes, spend N points greedily (score = %DPS + W x %EHP + M x %move speed + U x %move speed while
        using the main skill, per point), save the new build, reload it to
        verify, and print its PoB code. Without --points: the points refunded.
  python3 -I scripts/pob.py weights <pob code | file.xml> [--try "line|line"]
        What the main skill's damage is built from (increased/more/base totals and their sources) and the damage
        change from adding one generic modifier at a time: shows which factors are under-invested.
  python3 -I scripts/pob.py supports <pob code | file.xml> [--all] [--top 25]
        Every support gem in place of the main skill's weakest support (--all: in place of each; ~9 minutes).
  python3 -I scripts/pob.py uniques <pob code | file.xml> [--top 30]
        Every unique in PoB's list, one at a time in each matching gear slot (weapon of the same type, jewels).

Options for every command that takes a build (stats, nodes, value, swap, respec, weights, supports, uniques):
  --main "<Skill>"         make that skill the main skill (a gem socketed in a meta gem such as Hollow Form works)
  --config name=value,...  set Configuration inputs, e.g. usePowerCharges=true,conditionCritRecently=true
                           (names: Modules/ConfigOptions.lua in PoB; docs/pob.md lists common ones)
"""
import argparse, base64, json, os, re, subprocess, sys, tempfile, zlib
from pathlib import Path
from xml.sax.saxutils import quoteattr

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
        text = Path(code_or_path).read_text(encoding="utf-8", errors="replace").lstrip()
        if text.startswith("<"):
            return Path(code_or_path)
        code_or_path = text  # a file holding a PoB code, e.g. my-builds/<name>.pob
    if code_or_path.startswith("http"):
        sys.exit("Paste the PoB code itself (Export > copy), not a link.")
    data = code_or_path.strip().replace("-", "+").replace("_", "/")
    xml = zlib.decompress(base64.b64decode(data + "=" * (-len(data) % 4)))
    f = tempfile.NamedTemporaryFile("wb", suffix=".xml", delete=False)
    f.write(xml); f.close()
    return Path(f.name)


def to_code(xml_text):
    return base64.urlsafe_b64encode(zlib.compress(xml_text.encode("utf-8"), 9)).decode()


def _tmp(text):
    f = tempfile.NamedTemporaryFile("w", suffix=".xml", delete=False, encoding="utf-8")
    f.write(text); f.close()
    return Path(f.name)


def set_main_skill(xml, skill):
    """Point the build's main socket group (and active skill inside it) at the group that holds `skill`."""
    sets = re.search(r'<Skills[^>]*activeSkillSet="(\d+)"', xml)
    set_id = sets.group(1) if sets else None
    m = re.search(rf'<SkillSet id="{set_id}"[^>]*>(.*?)</SkillSet>', xml, re.S) if set_id else None
    region_start = m.start(1) if m else xml.index("<Skills")
    region = m.group(1) if m else xml[region_start:xml.index("</Skills>")]
    groups = list(re.finditer(r"<Skill [^>]*>.*?</Skill>", region, re.S))
    for gi, g in enumerate(groups, 1):
        gems = re.findall(r"<Gem [^>]*>", g.group(0))
        actives = [x for x in gems if "SupportGem" not in x]
        for ai, gem in enumerate(actives, 1):
            name = re.search(r'nameSpec="([^"]*)"', gem)
            if name and name.group(1).lower() == skill.lower():
                head = re.match(r"<Skill [^>]*>", g.group(0)).group(0)
                new_head = re.sub(r'mainActiveSkill="[^"]*"', f'mainActiveSkill="{ai}"', head)
                new_head = re.sub(r'mainActiveSkillCalcs="[^"]*"', f'mainActiveSkillCalcs="{ai}"', new_head)
                a = region_start + g.start()
                xml = xml[:a] + new_head + xml[a + len(head):]
                xml = re.sub(r'mainSocketGroup="\d+"', f'mainSocketGroup="{gi}"', xml, count=1)
                return xml
    sys.exit(f"--main: no gem named {skill!r} in the build's active skill set")


def set_config(xml, pairs):
    """Set Configuration inputs in the active config set (booleans for true/false, numbers, else strings)."""
    act = re.search(r'<Config[^>]*activeConfigSet="(\d+)"', xml)
    cid = act.group(1) if act else "1"
    m = re.search(rf'<ConfigSet id="{cid}"[^>]*>', xml)
    if not m:
        sys.exit("--config: the build has no ConfigSet; open and save it in PoB once")
    for pair in [p for p in pairs.split(",") if p.strip()]:
        name, _, val = pair.partition("=")
        name, val = name.strip(), val.strip()
        if not re.fullmatch(r"[A-Za-z0-9_]+", name):
            sys.exit(f"--config: bad input name {name!r}")
        if val.lower() in ("true", "false", ""):
            el = f'<Input name="{name}" boolean="{(val or "true").lower()}"/>'
        elif re.fullmatch(r"-?\d+(\.\d+)?", val):
            el = f'<Input name="{name}" number="{val}"/>'
        else:
            el = f'<Input name="{name}" string={quoteattr(val)}/>'
        xml = re.sub(rf'\s*<Input name="{name}" [^>]*/>', "", xml)
        m = re.search(rf'<ConfigSet id="{cid}"[^>]*>', xml)
        xml = xml[:m.end()] + "\n\t\t\t" + el + xml[m.end():]
    return xml


def build_xml(code_or_path, opts):
    """The build as an XML file, with --main and --config applied."""
    path = to_xml(code_or_path)
    if not (opts.get("main") or opts.get("config")):
        return path
    xml = path.read_text(encoding="utf-8")
    if opts.get("main"):
        xml = set_main_skill(xml, opts["main"])
    if opts.get("config"):
        xml = set_config(xml, opts["config"])
    return _tmp(xml)


def pop_build_opts(argv):
    """Take --main and --config out of argv (they apply to every build command)."""
    opts, rest, i = {}, [], 0
    while i < len(argv):
        if argv[i] in ("--main", "--config") and i + 1 < len(argv):
            opts[argv[i][2:]] = argv[i + 1]; i += 2
        else:
            rest.append(argv[i]); i += 1
    return opts, rest


def pct(new, old):
    return 100 * (new - old) / old if old else 0.0


def value_cmd(argv):
    ap = argparse.ArgumentParser(); ap.add_argument("build"); ap.add_argument("--top", type=int, default=25)
    a = ap.parse_args(argv)
    d = run("build_value.lua", str(build_xml(a.build, OPTS)), "value")[0]
    b, p = d["base"], d["points"]
    print(f"DPS {b['dps']:,.0f}  EHP {b['ehp']:,.0f}  life {b['life']}  ES {b['es']}  evasion {b['evasion']}  "
          f"res {b['fire']}/{b['cold']}/{b['lightning']}/{b['chaos']}")
    print(f"points: main {p['main']}, weapon set 1 {p['weapon_set_1']}, weapon set 2 {p['weapon_set_2']} "
          f"(spent {p['spent']} = main + the larger set; max {p['weapon_set_max']} per set). "
          "PoB calculates with weapon set 1 active: weapon set 2 passives show 0 here.")
    reserved = sum(x["spirit"] for x in d["spirit"])
    print(f"Spirit {b['spirit']}, reserved {reserved}: " + ", ".join(f"{x['skill']} {x['spirit']}" for x in d["spirit"]))
    if b.get("spirit_unreserved") is not None and b["spirit_unreserved"] < 0:
        print(f"WARNING: Spirit over-reserved by {-b['spirit_unreserved']}; the game cannot run all of these, "
              "and PoB's numbers include them")
    for k in ("str", "dex", "int"):
        if b.get(k) is not None and b.get("req_" + k) is not None:
            print(f"   {k}: {b[k]} (required {b['req_' + k]})" + ("  BELOW REQUIREMENT" if b[k] < b["req_" + k] else ""))
    mode = {0: "main", 1: "ws1", 2: "ws2"}
    rows = sorted(d.get("nodes", []), key=lambda n: pct(n["dps"], b["dps"]) + pct(n["ehp"], b["ehp"]), reverse=True)
    print(f"\nWeakest {a.top} allocated passives (change if removed; leaf = removable alone):")
    print("  dps%   ehp%  set   leaf  node (id): stats")
    for n in rows[:a.top]:
        st = " | ".join(n.get("stats") or [])
        print(f"{pct(n['dps'], b['dps']):+6.1f} {pct(n['ehp'], b['ehp']):+6.1f}  {mode.get(n['mode'], n['mode']):<4}  "
              f"{'yes' if n['depends'] <= 1 else 'no ':<4}  {n['name']} ({n['id']}): {st[:90]}")
    print("\nItems (change if the slot were empty):")
    for it in sorted(d.get("items", []), key=lambda x: x["slot"]):
        print(f"  {it['slot']:<16} dps {pct(it['dps'], b['dps']):+6.1f}%  ehp {pct(it['ehp'], b['ehp']):+6.1f}%  "
              f"life {it['life'] - b['life']:+5d}  ES {it['es'] - b['es']:+5d}  "
              f"res {it['fire'] - b['fire']:+d}/{it['cold'] - b['cold']:+d}/{it['lightning'] - b['lightning']:+d}/{it['chaos'] - b['chaos']:+d}  {it['name']}")
    print("\nZero means PoB sees no change, not that a node is useless: attributes for requirements, speed under meta "
          "skills, weapon set 2, mana sustain and conditions off in Configuration all read 0. See docs/pob.md.")


def swap_cmd(argv):
    ap = argparse.ArgumentParser(); ap.add_argument("build"); ap.add_argument("items")
    a = ap.parse_args(argv)
    d = run("build_value.lua", str(build_xml(a.build, OPTS)), "swap", str(Path(a.items).resolve()))[0]
    b = d["base"]
    print(f"now: DPS {b['dps']:,.0f}  EHP {b['ehp']:,.0f}  res {b['fire']}/{b['cold']}/{b['lightning']}/{b['chaos']}  "
          f"attr {b['str']}/{b['dex']}/{b['int']} (req {b['req_str']}/{b['req_dex']}/{b['req_int']})  Spirit {b['spirit']}")
    for s in d.get("swaps", []):
        if "error" in s:
            print(f"  {s['label']}: PoB could not read the item: {s['error'][:200]}"); continue
        warn = []
        for k, cap in (("fire", 75), ("cold", 75), ("lightning", 75)):
            if s[k] < b[k] and s[k] < cap:
                warn.append(f"{k} {s[k]}%")
        for k in ("str", "dex", "int"):
            if s[k] < s["req_" + k]:
                warn.append(f"{k} {s[k]} < {s['req_' + k]} required")
        print(f"  {s['label']}: dps {pct(s['dps'], b['dps']):+.1f}%  ehp {pct(s['ehp'], b['ehp']):+.1f}%  "
              f"life {s['life'] - b['life']:+d}  ES {s['es'] - b['es']:+d}  Spirit {s['spirit']}"
              + (f"  CHECK: {', '.join(warn)}" if warn else ""))


def respec_cmd(argv):
    ap = argparse.ArgumentParser(); ap.add_argument("build"); ap.add_argument("--refund", default="")
    ap.add_argument("--points", type=int); ap.add_argument("--ehp-weight", type=float, default=0.0)
    ap.add_argument("--mode", choices=["main", "ws1", "ws2"], default="main"); ap.add_argument("--out", default="")
    ap.add_argument("--ms-weight", type=float, default=0.0, help="worth of 1%% movement speed in %% DPS")
    ap.add_argument("--move-use-weight", type=float, default=0.0,
                    help="worth of 1%% movement speed while using the main skill in %% DPS")
    a = ap.parse_args(argv)
    refund = [x for x in a.refund.split(",") if x.strip()]
    points = a.points if a.points is not None else len(refund)
    out = Path(a.out).resolve() if a.out else Path(tempfile.NamedTemporaryFile(suffix=".xml", delete=False).name)
    mode = {"main": "0", "ws1": "1", "ws2": "2"}[a.mode]
    d = run("respec.lua", str(build_xml(a.build, OPTS)), ",".join(refund), str(points), str(a.ehp_weight), mode, str(out),
          str(a.ms_weight), str(a.move_use_weight))[0]
    b = d["before"]
    if d["not_allocated"]:
        print("not allocated, ignored:", d["not_allocated"])
    print("refunded:", ", ".join(f"{r['name']} ({r['id']})" for r in d["refunds"]) or "nothing")
    if d["orphans"]:
        print("WARNING: these lose their connection and PoB will drop them:",
              ", ".join(f"{o['name']} ({o['id']})" for o in d["orphans"]))
    print(f"after refund: DPS {pct(d['after_refund']['dps'], b['dps']):+.1f}%  EHP {pct(d['after_refund']['ehp'], b['ehp']):+.1f}%")
    for p in d["picks"]:
        print(f"  take {p['target']} ({p['id']}): {p['cost']} pt, {p['score_per_point']:.2f}/pt via "
              + ", ".join(f"{x['name']} ({x['id']})" for x in p["path"]))
    # verify by loading the saved build, as PoB will when Eric imports the code
    v = run("build_stats.lua", str(out))[0]["base"]
    vd = v.get("FullDPS") or v.get("CombinedDPS") or v.get("TotalDPS") or 0
    print(f"result (reloaded): DPS {vd:,.0f} ({pct(vd, b['dps']):+.1f}%)  EHP {v.get('TotalEHP', 0):,.0f} "
          f"({pct(v.get('TotalEHP', 0), b['ehp']):+.1f}%)  points {d['points']}")
    if a.ms_weight or a.move_use_weight:
        print(f"movement speed x{d['after'].get('ms', 1):.3f}, while using the main skill x{d['after'].get('move_use', 1):.3f}")
    print(f"saved {out}\nPoB code:\n{to_code(out.read_text(encoding='utf-8'))}")


def weights_cmd(argv):
    ap = argparse.ArgumentParser(); ap.add_argument("build")
    ap.add_argument("--try", dest="extra", default="", help='more modifier lines to test, separated by "|"')
    a = ap.parse_args(argv)
    d = run("build_scan.lua", str(build_xml(a.build, OPTS)), "weights", a.extra)[0]
    o = d["output"]
    print(f"main skill: {d['skill']}  DPS {d['base']['dps']:,.0f}  crit {o.get('CritChance') or 0:.1f}%  "
          f"crit x{o.get('CritMultiplier') or 0:.2f}  uses/s {o.get('Speed') or 0:.2f}")
    print("\nWhat the damage is built from (a big increased total on a small base = flat additions pay most):")
    for f in d["factors"]:
        t = f["total"]
        if (f["type"] == "MORE" and abs(t - 1) < 1e-9) or (f["type"] != "MORE" and not t):
            continue
        shown = f"x{t:.2f}" if f["type"] == "MORE" else f"{t:g}"
        print(f"  {f['type']:<4} {f['stat']:<30} {shown:>8}   " + ", ".join(f["sources"][:6])
              + (" ..." if len(f["sources"]) > 6 else ""))
    print("\nAdding one modifier at a time (damage change of the main skill):")
    for w in sorted(d["weights"], key=lambda w: -w["pct"]):
        print(f"  {w['pct']:+7.2f}%  {w['mod']}")
    print("\n0 means PoB sees no change for this skill, not that the stat does nothing in game (docs/pob.md).")


def supports_cmd(argv):
    ap = argparse.ArgumentParser(); ap.add_argument("build"); ap.add_argument("--all", action="store_true")
    ap.add_argument("--top", type=int, default=25)
    a = ap.parse_args(argv)
    d = run("build_scan.lua", str(build_xml(a.build, OPTS)), "supports", "all" if a.all else "")[0]
    print(f"main skill: {d['skill']}  DPS {d['base']['dps']:,.0f}")
    print("current supports (damage without it):", ", ".join(f"{c['gem']} {c['without']:+.1f}%" for c in d["current"]))
    best = {}
    for r in d["rows"]:
        if r["gem"] not in best or r["pct"] > best[r["gem"]]["pct"]:
            best[r["gem"]] = r
    print(f"\nBest {a.top} replacements:")
    for r in sorted(best.values(), key=lambda r: -r["pct"])[:a.top]:
        print(f"  {r['pct']:+6.1f}%  {r['gem']} (instead of {r['replaces']})")
    print("\nCheck each gem's text and the newest patch notes: PoB assumes conditions (combo, distance, empowered)"
          " that a skill used by images or totems may never meet.")


def uniques_cmd(argv):
    ap = argparse.ArgumentParser(); ap.add_argument("build"); ap.add_argument("--top", type=int, default=30)
    a = ap.parse_args(argv)
    d = run("build_scan.lua", str(build_xml(a.build, OPTS)), "uniques")[0]
    b = d["base"]
    best = {}
    for r in d["rows"]:
        r["d"], r["e"] = pct(r["dps"], b["dps"]), pct(r["ehp"], b["ehp"])
        if r["name"] not in best or r["d"] + r["e"] / 2 > best[r["name"]]["d"] + best[r["name"]]["e"] / 2:
            best[r["name"]] = r
    print(f"{len(best)} uniques tested in their slots (median rolls). Best by damage:")
    for r in sorted(best.values(), key=lambda r: -r["d"])[:a.top]:
        warn = [f"{k} {r[k]}%" for k in ("fire", "cold", "lightning") if r[k] < 75 and r[k] < b[k]]
        warn += [f"{k} {r[k]}<{r['req_' + k]}" for k in ("str", "dex", "int") if r[k] < r["req_" + k]]
        print(f"  dps {r['d']:+6.1f}%  ehp {r['e']:+6.1f}%  {r['slot']:<12} {r['name']} ({r['base_type']})"
              + (f"  CHECK: {', '.join(warn)}" if warn else ""))
    print("\nOne item at a time: a unique that needs a tree or gear change to work will not show here. "
          "Check data/uniques/uniques.jsonl patch_changes before buying.")


OPTS = {}


def main():
    global OPTS
    OPTS, sys.argv[1:] = pop_build_opts(sys.argv[1:])
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    cmds = {"value": value_cmd, "swap": swap_cmd, "respec": respec_cmd, "weights": weights_cmd,
            "supports": supports_cmd, "uniques": uniques_cmd}
    if sys.argv[1] in cmds:
        cmds[sys.argv[1]](sys.argv[2:])
        return
    if sys.argv[1] == "nodes":
        ap = argparse.ArgumentParser(); ap.add_argument("cmd"); ap.add_argument("cls"); ap.add_argument("skill", nargs="?")
        ap.add_argument("--level", default="90"); ap.add_argument("--gem", default="20")
        ap.add_argument("--asc", default=""); ap.add_argument("--top", type=int, default=40)
        ap.add_argument("--weapon", default="", help="plain weapon base for attack skills, e.g. 'Gemini Bow'")
        ap.add_argument("--by", choices=["path", "node"], default="path")
        a = ap.parse_args()
        build_mode = a.skill is None
        if build_mode:
            rows = run("node_power.lua", str(build_xml(a.cls, OPTS)))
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
        xml = build_xml(sys.argv[2], OPTS)
        print(json.dumps(run("build_stats.lua", str(xml), *sys.argv[3:])[0], indent=1))
    elif sys.argv[1] == "import":
        xml = run("import_character.lua", str(Path(sys.argv[2]).resolve()), raw=True)
        if "--code" in sys.argv:
            print(to_code(xml))
        else:
            print(xml)
    elif sys.argv[1] == "make":
        a = sys.argv[2:] + [""] * 4
        print(run("make_build.lua", a[0], a[1], a[2] or "90", a[3], raw=True))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
