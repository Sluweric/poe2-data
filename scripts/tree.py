#!/usr/bin/env python3
"""Passive tree helper for agents and humans.

  python3 -I scripts/tree.py find <text>                 nodes whose name or stats contain text
  python3 -I scripts/tree.py node <id|name>               full record of one node
  python3 -I scripts/tree.py path <class> <id|name>       cheapest path (point cost) from a class start
  python3 -I scripts/tree.py near <class> <points> [kind] notables/keystones reachable within N points
  python3 -I scripts/tree.py sum <id> <id> ...            summed stat lines of a node set
  python3 -I scripts/tree.py skill "<Skill>" [class pts]  nodes whose tags match the skill's types (keyword
                                                          match, approximate; exact: scripts/pob.py nodes)

Rules encoded here (verify against docs/tree/README.md):
  * Main-tree paths never enter ascendancy nodes, masteries, anoint-only nodes or another class's start.
  * Multiple-choice option nodes are not walkable; you pick one when allocating the parent.
  * Cost counts every allocated node after the class start (the start itself is free).
"""
import heapq, json, re, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from common import read_jsonl  # noqa: E402

NODES = {n["id"]: n for n in read_jsonl(ROOT / "data/tree/nodes.jsonl")}
CLASSES = json.loads((ROOT / "data/tree/classes.json").read_text(encoding="utf-8"))


def resolve(q):
    if q in NODES:
        return NODES[q]
    hits = [n for n in NODES.values() if n["name"].lower() == q.lower()]
    if len(hits) == 1:
        return hits[0]
    if hits:
        sys.exit(f"ambiguous name {q!r}: " + ", ".join(f"{h['id']}({h['kind']})" for h in hits))
    sys.exit(f"no node {q!r}")


def class_start(name):
    for c in CLASSES:
        if c["name"].lower() == name.lower():
            return c["start_node"]
    sys.exit("unknown class; one of: " + ", ".join(c["name"] for c in CLASSES))


def walkable(n, start):
    if n["id"] == start:
        return True
    if n.get("ascendancy") or n.get("anoint_only") or n.get("choice_option"):
        return False
    if n["kind"] in ("mastery", "class_start", "ascendancy_start"):
        return False
    return True


def dijkstra(start):
    dist, prev = {start: 0}, {}
    pq = [(0, start)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        for v in NODES[u]["links"]:
            if v not in NODES or not walkable(NODES[v], start):
                continue
            if d + 1 < dist.get(v, 1e9):
                dist[v] = d + 1; prev[v] = u
                heapq.heappush(pq, (d + 1, v))
    return dist, prev


# Skill type (PoB/RePoE skill_types) -> tree node tags (scripts/common.py derive_tags) that usually scale it.
SKILL_TYPE_TAGS = {
    "Spell": ["spell", "cast_speed"], "Attack": ["attack", "attack_speed", "accuracy"], "Melee": ["melee", "strike"],
    "Projectile": ["projectile", "projectile_speed"], "Area": ["area"], "Duration": ["duration"],
    "Cold": ["cold", "elemental", "chill", "freeze"], "Fire": ["fire", "elemental", "ignite"],
    "Lightning": ["lightning", "elemental", "shock"], "Chaos": ["chaos", "poison"], "Physical": ["physical", "bleed"],
    "Minion": ["minion"], "Totem": ["totem"], "Trapped": ["trap"], "Warcry": ["warcry"], "Herald": ["herald"],
    "Aura": ["aura", "presence"], "Curse": ["curse"], "Mark": ["mark"], "DamageOverTime": ["damage_over_time"],
    "Damage": ["critical", "penetration", "extra_damage", "exposure"], "Persistent": ["reservation", "spirit"],
    "Cooldown": ["cooldown"], "Channel": [], "Nova": ["area"], "Shapeshift": ["shapeshift"],
    "Invocation": ["invocation"], "Remnant": ["remnant"], "Hazard": ["hazard"],
}
# Tags that mean a node is for something else (skip unless the skill has that type too).
EXCLUSIVE = {"attack": "Attack", "spell": "Spell", "minion": "Minion", "melee": "Melee", "totem": "Totem",
             "trap": "Trapped", "projectile": "Projectile", "bow": "Attack", "crossbow": "Attack",
             "fire": "Fire", "cold": "Cold", "lightning": "Lightning", "chaos": "Chaos", "physical": "Physical",
             "warcry": "Warcry", "curse": "Curse", "mark": "Mark", "herald": "Herald", "invocation": "Invocation"}


def skill_nodes(skill_name, cls=None):
    rec = None
    for f in ("actives.jsonl", "supports.jsonl"):
        for r in read_jsonl(ROOT / "data/skills" / f):
            if r["name"].lower() == skill_name.lower():
                rec = r; break
        if rec:
            break
    if not rec:
        sys.exit(f"skill not found: {skill_name}")
    types = set(rec.get("skill_types") or [])
    want = {t for st in types for t in SKILL_TYPE_TAGS.get(st, [])}
    out = []
    for n in NODES.values():
        n = view(n, cls)
        tags = set(n.get("tags") or [])
        if not (tags & want) or n.get("ascendancy") or n["kind"] in ("class_start", "ascendancy_start", "mastery"):
            continue
        if any(t in tags and EXCLUSIVE[t] not in types for t in EXCLUSIVE):
            # mixed nodes (e.g. "spell and attack damage") stay if one side matches; pure off-type nodes drop
            if not any(t in tags and EXCLUSIVE[t] in types for t in EXCLUSIVE):
                continue
        out.append((sorted(tags & want), n))
    return rec, types, out


def view(n, cls=None):
    """The node as a class sees it: some nodes are replaced for Witch, Druid, Huntress or Abyssal Lich."""
    v = (n.get("class_variants") or {}).get(cls) if cls else None
    return {**n, **v, "base_name": n["name"]} if v else n


def show(n):
    return f"{n['id']:>6} {n['kind']:<10} {n['name']}: " + " | ".join(n["stats"])


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "find":
        rx = re.compile(re.escape(" ".join(args)), re.I)
        for n in NODES.values():
            if rx.search(n["name"]) or any(rx.search(s) for s in n["stats"]):
                print(show(n) + (f"  [ascendancy: {n['ascendancy']}]" if n.get("ascendancy") else ""))
            for cl, v in (n.get("class_variants") or {}).items():
                if rx.search(v["name"]) or any(rx.search(s) for s in v["stats"]):
                    print(show({**n, **v}) + f"  [{cl} only; replaces {n['name']}]")
    elif cmd == "node":
        print(json.dumps(resolve(" ".join(args)), indent=1, ensure_ascii=False))
    elif cmd == "path":
        start = class_start(args[0]); target = resolve(" ".join(args[1:]))["id"]
        dist, prev = dijkstra(start)
        if target not in dist:
            sys.exit("unreachable from that start with main-tree rules")
        chain = [target]
        while chain[-1] != start:
            chain.append(prev[chain[-1]])
        print(f"cost {dist[target]} points")
        for nid in reversed(chain[:-1]):
            print("  " + show(view(NODES[nid], args[0])))
    elif cmd == "near":
        start = class_start(args[0]); limit = int(args[1]); kinds = args[2:] or ["notable", "keystone", "jewel_socket"]
        dist, _ = dijkstra(start)
        rows = sorted((d, nid) for nid, d in dist.items() if d <= limit and NODES[nid]["kind"] in kinds)
        for d, nid in rows:
            print(f"{d:>3}  " + show(view(NODES[nid], args[0])))
    elif cmd == "sum":
        acc = defaultdict(int)
        for q in args:
            for s in resolve(q)["stats"]:  # base stats; class variants: see `node`
                acc[s] += 1
        for s, k in sorted(acc.items()):
            print(f"{k}x  {s}")
    elif cmd == "skill":
        rec, types, rows = skill_nodes(args[0], args[1] if len(args) > 1 else None)
        dist = dijkstra(class_start(args[1]))[0] if len(args) > 2 else None
        limit = int(args[2]) if len(args) > 2 else None
        print(f"{rec['name']} types: {', '.join(sorted(types))}")
        print("Approximate (tag keyword match). For real numbers use scripts/pob.py nodes.\n")
        order = {"keystone": 0, "notable": 1, "small": 2}
        for tags, n in sorted(rows, key=lambda r: (order.get(r[1]["kind"], 3), r[1]["name"])):
            if dist is not None and dist.get(n["id"], 999) > limit:
                continue
            d = f"{dist[n['id']]:>3} " if dist is not None else ""
            if n["kind"] in ("keystone", "notable") or dist is not None:
                print(d + show(n) + f"  [{','.join(tags)}]")
        print(f"\n{len(rows)} nodes match (small passives listed only with a class and point limit)")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
