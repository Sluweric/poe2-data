#!/usr/bin/env python3
"""Build levelling (campaign) trees forward from level 1 with Path of Building, one tree per stage.

  python3 -I scripts/levelling_tree.py <template PoB code | build.xml> --stages "<stage>,<stage>,..."
        [--score-at <level>:<gem level>] [--ehp-weight 0.3] [--ms-weight 2] [--move-use-weight 0.5]
        [--keep-trees 7-12] [--out levelling.xml] [--main "<Skill>"] [--config name=value,...]

  <stage> = <character level>:<skill gem level>:<passive points>[:<ascendancy node ids separated by |>]
            passive points = level - 1 + quest points so far (1.0: 4 per finished act, docs/campaign.md).
            Gem level 0 keeps the template's gem levels.

How it works (docs/build-planning.md, "Campaign trees"):
1. The template gives class, skills, supports, gear and Configuration. Use campaign gear (a levelling weapon,
   simple life/evasion pieces) and a campaign enemy (--config enemyIsBoss=None for packs, Boss for act bosses):
   values at level 30-60 differ from endgame values.
2. One greedy run (pob/respec.lua) spends the last stage's points from the class start, scored per point on
   % DPS + W x % EHP + M x % movement speed + U x % movement speed while using the main skill. PoB's DPS ignores
   speed, so without M and U movement nodes score 0. The run is made at --score-at (default: the middle stage).
3. The pick order is the levelling order (each path from the tree outwards); stage N gets the first N points,
   so every tree adds to the one before.
4. Attribute nodes: in levelling order, each goes to the attribute furthest below the requirement of its stage
   and the next one; the rest go to whichever attribute scores best.
5. The result is the template with one tree per stage (titles "01. Lv 12 (15 points)", ...) plus any template
   trees kept with --keep-trees, a table of each stage's numbers and the numbered order for
   scripts/treemap.py --order.

Compare the result with the best public trees at the same points before using it (step 4 of the guide).
"""
import argparse, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import pob  # noqa: E402
from common import read_jsonl  # noqa: E402

NODES = {n["id"]: n for n in read_jsonl(ROOT / "data/tree/nodes.jsonl")}


def parse_stages(text):
    out = []
    for part in [p for p in text.split(",") if p.strip()]:
        f = part.strip().split(":")
        if len(f) < 3:
            sys.exit(f"--stages: {part!r} needs level:gem:points[:asc|asc]")
        asc = [x for x in (f[3].split("|") if len(f) > 3 else []) if x]
        out.append({"level": int(f[0]), "gem": int(f[1]), "points": int(f[2]), "asc": asc})
    return out


def set_level_gems(xml, level, gem):
    xml = re.sub(r'(<Build [^>]*?)level="\d+"', rf'\g<1>level="{level}"', xml, count=1)
    xml = xml.replace('characterLevelAutoMode="true"', 'characterLevelAutoMode="false"')
    if gem:
        xml = re.sub(r'(gemId="Metadata/Items/Gems?/SkillGem(?![A-Za-z]*Support)[A-Za-z]*" level=")\d+"',
                     rf'\g<1>{gem}"', xml)
    return xml


def spec_xml(title, cls_id, asc_id, nodes, attr):
    groups = {a: ",".join(i for i, v in attr.items() if v == a and i in nodes) for a in "dis"}
    return (f'<Spec title="{title}" ascendClassId="{asc_id}" ascendancyInternalId="" classId="{cls_id}" '
            f'classInternalId="{cls_id}" masteryEffects="" nodes="{",".join(nodes)}" secondaryAscendClassId="nil" '
            f'treeVersion="{TREE_VERSION}"><WeaponSet1 nodes=""/><WeaponSet2 nodes=""/><Sockets/><Overrides>'
            f'<AttributeOverride dexNodes="{groups["d"]}" intNodes="{groups["i"]}" strNodes="{groups["s"]}"/>'
            f'</Overrides></Spec>')


def with_tree(xml, specs, active=1):
    return re.sub(r"<Tree [^>]*>.*?</Tree>", lambda m: f'<Tree activeSpec="{active}">' + "\n".join(specs) + "</Tree>",
                  xml, count=1, flags=re.S)


def stats(xml):
    return pob.run("build_stats.lua", str(pob._tmp(xml)))[0]["base"]


def main():
    global TREE_VERSION
    opts, argv = pob.pop_build_opts(sys.argv[1:])
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("build"); ap.add_argument("--stages", required=True)
    ap.add_argument("--score-at", default=""); ap.add_argument("--ehp-weight", type=float, default=0.3)
    ap.add_argument("--ms-weight", type=float, default=2.0); ap.add_argument("--move-use-weight", type=float, default=0.5)
    ap.add_argument("--keep-trees", default="", help="template trees to keep after the stages, e.g. 7-12")
    ap.add_argument("--out", default="levelling.xml")
    a = ap.parse_args(argv)
    stages = parse_stages(a.stages)
    template = pob.build_xml(a.build, opts).read_text(encoding="utf-8")
    old_specs = re.findall(r"<Spec [^>]*>.*?</Spec>|<Spec [^>]*/>", template, re.S)
    first = old_specs[0] if old_specs else ""
    cls_id = (re.search(r'classId="(\d+)"', first) or [None, "0"])[1]
    asc_id = (re.search(r'ascendClassId="(\d+)"', first) or [None, "0"])[1]
    TREE_VERSION = (re.search(r'treeVersion="([^"]+)"', first) or [None, "1_0"])[1]
    cls = re.search(r'className="([^"]+)"', template).group(1)
    start = next((i for i, n in NODES.items() if cls in (n.get("class_start_for") or [])), None)
    if not start:
        sys.exit(f"no class start for {cls} in data/tree/nodes.jsonl")

    # 1. one greedy run over the whole budget
    lvl, gem = (stages[len(stages) // 2]["level"], stages[len(stages) // 2]["gem"])
    if a.score_at:
        lvl, gem = (int(x) for x in a.score_at.split(":"))
    last = stages[-1]
    x = with_tree(set_level_gems(template, lvl, gem), [spec_xml("score", cls_id, asc_id, [start] + last["asc"], {})])
    out = pob._tmp("")
    print(f"scoring {last['points']} points at level {lvl}, gem level {gem} (a few minutes)...", file=sys.stderr)
    d = pob.run("respec.lua", str(pob._tmp(x)), "", str(last["points"]), str(a.ehp_weight), "0", str(out),
                str(a.ms_weight), str(a.move_use_weight))[0]
    order = []
    for p in d["picks"]:
        for n in reversed(p["path"]):
            if str(n["id"]) not in order:
                order.append(str(n["id"]))

    # 2. stages, attributes in levelling order
    attr, specs, rows = {}, [], []
    for k, st in enumerate(stages):
        nodes = order[:st["points"]]
        nxt = stages[min(k + 1, len(stages) - 1)]
        new = [i for i in nodes if NODES.get(i, {}).get("kind") == "attribute" and i not in attr]
        for i in new:
            attr[i] = "s"

        def build(at):
            return set_level_gems(with_tree(template, [spec_xml("t", cls_id, asc_id, [start] + nodes + st["asc"], at)]),
                                  st["level"], st["gem"])
        s = stats(build(attr))
        nx = stats(with_tree(set_level_gems(template, nxt["level"], nxt["gem"]),
                             [spec_xml("t", cls_id, asc_id, [start] + nodes + nxt["asc"], attr)]))
        need = {key: max(s.get("Req" + key, 0), nx.get("Req" + key, 0)) for key in ("Str", "Dex", "Int")}
        have = {key: s.get(key, 0) for key in ("Str", "Dex", "Int")}
        free = list(new)
        while free:
            gaps = {"Int": need["Int"] - have["Int"], "Dex": need["Dex"] - have["Dex"], "Str": need["Str"] - (have["Str"] - 5)}
            key = max(gaps, key=gaps.get)
            if gaps[key] <= 0:
                break
            i = free.pop(0)
            if key != "Str":
                attr[i] = key[0].lower(); have[key] += 5; have["Str"] -= 5
        if free:
            best, best_s = None, None
            for choice in "sdi":
                for i in free:
                    attr[i] = choice
                v = stats(build(attr))
                if best_s is None or (pob.pct(v["CombinedDPS"], best_s["CombinedDPS"])
                                      + a.ehp_weight * pob.pct(v["TotalEHP"], best_s["TotalEHP"]) > 0):
                    best, best_s = choice, v
            for i in free:
                attr[i] = best
        s = stats(build(attr))
        title = f"{k + 1:02d}. Lv {st['level']} ({st['points']} points)"
        specs.append(spec_xml(title, cls_id, asc_id, [start] + nodes + st["asc"], attr))
        short = [key for key in ("Str", "Dex", "Int") if s.get(key, 0) < s.get("Req" + key, 0)]
        rows.append((title, s, short))

    keep = []
    if a.keep_trees:
        lo, _, hi = a.keep_trees.partition("-")
        keep = old_specs[int(lo) - 1:int(hi or lo)]
    result = with_tree(template, specs + keep, active=len(specs))
    Path(a.out).write_text(result, encoding="utf-8")
    Path(a.out).with_suffix(".order.txt").write_text(",".join(order) + "\n", encoding="utf-8")

    print(f"{'tree':<28} {'DPS':>8} {'EHP':>7} {'life':>6} {'move':>6} {'move using':>10}  attributes")
    for title, s, short in rows:
        print(f"{title:<28} {s['CombinedDPS']:>8,.0f} {s['TotalEHP']:>7,.0f} {s['Life']:>6} "
              f"{100 * (s.get('EffectiveMovementSpeedMod', 1) - 1):>+5.0f}% "
              f"{100 * s.get('MovementSpeedWhileUsingSkill', 0):>9.0f}%  "
              + ("short: " + ", ".join(short) if short else "ok"))
    print("\nLevelling order (notables, keystones, jewel sockets):")
    for k, i in enumerate(order, 1):
        n = NODES.get(i, {})
        if n.get("kind") in ("notable", "keystone", "jewel_socket"):
            print(f"  {k:3d}  {n.get('name')} ({i})")
    print(f"\nsaved {a.out} and {Path(a.out).with_suffix('.order.txt')}; map: python3 -I scripts/treemap.py "
          f"<empty build> --to {a.out} --order \"$(cat {Path(a.out).with_suffix('.order.txt')})\" --png map.png")
    print("PoB code:\n" + pob.to_code(result))


TREE_VERSION = "1_0"
if __name__ == "__main__":
    main()
