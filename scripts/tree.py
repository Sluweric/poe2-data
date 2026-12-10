#!/usr/bin/env python3
"""Passive tree helper for agents and humans.

  python3 -I scripts/tree.py find <text>                 nodes whose name or stats contain text
  python3 -I scripts/tree.py node <id|name>               full record of one node
  python3 -I scripts/tree.py path <class> <id|name>       cheapest path (point cost) from a class start
  python3 -I scripts/tree.py near <class> <points> [kind] notables/keystones reachable within N points
  python3 -I scripts/tree.py sum <id> <id> ...            summed stat lines of a node set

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
            print("  " + show(NODES[nid]))
    elif cmd == "near":
        start = class_start(args[0]); limit = int(args[1]); kinds = args[2:] or ["notable", "keystone", "jewel_socket"]
        dist, _ = dijkstra(start)
        rows = sorted((d, nid) for nid, d in dist.items() if d <= limit and NODES[nid]["kind"] in kinds)
        for d, nid in rows:
            print(f"{d:>3}  " + show(NODES[nid]))
    elif cmd == "sum":
        acc = defaultdict(int)
        for q in args:
            for s in resolve(q)["stats"]:
                acc[s] += 1
        for s, k in sorted(acc.items()):
            print(f"{k}x  {s}")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
