#!/usr/bin/env python3
"""Synergy catalogue: which skills, supports, passives, ascendancy nodes and uniques make, spend, need or scale
the same game mechanic (Power Charges, Infusions, Shock, Combo, Glory, ...). See docs/synergy.md.

  python3 -I scripts/synergy.py build                    # regenerate data/synergy/ from data/ + sources/synergy/
  python3 -I scripts/synergy.py skill "<Skill>"          # what the skill makes/spends/needs, and what pays off on it
  python3 -I scripts/synergy.py mechanic "<Mechanic>"    # every producer, consumer, payoff and scaler
  python3 -I scripts/synergy.py asc "<Ascendancy>"       # per node: the mechanics it uses and skills that feed them
  python3 -I scripts/synergy.py queue [--asc X] [--kind keystone]  # lines no rule and no Path of Building reading explain
  python3 -I scripts/synergy.py mechanics                # the mechanic list with link counts

Inputs: sources/synergy/mechanics.json (hand-written rules), sources/synergy/curated.jsonl (cited combos),
sources/wiki/interactions.jsonl (poe2wiki interaction notes). Outputs: data/synergy/links.jsonl and
research-queue.jsonl (generated; never edit by hand). Links are DERIVED from stat id words, Path of Building's
reading and skill text: a search aid that points at candidates. Check every combo against the exact game text,
the newest patch notes and Path of Building before relying on it.
"""
import json, re, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from common import read_jsonl  # noqa: E402

DATA, SRC = ROOT / "data", ROOT / "sources"
OUT = DATA / "synergy"
MECH_FILE = SRC / "synergy" / "mechanics.json"
CURATED = SRC / "synergy" / "curated.jsonl"
WIKI = SRC / "wiki" / "interactions.jsonl"

# Role of an entity towards a mechanic. Order = priority when one stat matches several ways.
ROLES = ["blocks", "triggers", "consumes", "requires", "produces", "scales", "related"]
ROLE_WORDS = {
    "produces": "makes or applies it", "consumes": "spends it", "requires": "pays off on it (needs it)",
    "scales": "makes it stronger, longer or more", "triggers": "triggers on or with it",
    "blocks": "prevents it (often on you: immunity)", "related": "mentions it",
}

# --- stat id words -> role. The mechanic's own match splits the id into pre / post.
R_BLOCK = re.compile(r"(^|_)(cannot|never|immune|immunity|avoid|unaffected|no)(_|$)")
R_BLOCK_NOT = re.compile(r"while_not|not_on_low|if_not|never_expire|cannot_be_reflected")
R_TRIGGER = re.compile(r"trigger|(^|_)cast_on_|chance_to_cast|_echo")
R_CONSUME = re.compile(r"consum|spend|spent|expend|(^|_)remove|(^|_)lose_|sacrific")
R_COND = re.compile(r"(^|_)(per|while|if|vs|against|with|during|when|on|from|near|in|recently|requires?|required|"
                    r"for_each|for|at|of)_(\w+_)?$")
R_PRODUCE_PRE = re.compile(r"(^|_)(gain|grant|add|create|generate|generates|spawn|inflict|apply|cause|leave|summon|"
                           r"chance|can|base_chance|build|buildup|always|all_damage_can)(_|$)")
R_PRODUCE_POST = re.compile(r"^_?(chance|buildup|on_|when_|instead|_?applied|_?inflicted)")
R_SCALE = re.compile(r"effect|duration|magnitude|maximum|(^|_)max_|limit|number|additional|stack|_\+%|threshold|"
                     r"radius|area|range|cooldown|_ms$|_per_minute")

# --- text (skill descriptions) -> role, by verbs in the same sentence
T_BLOCK = re.compile(r"\b(cannot|can't|does not|do not|never|unable)\b", re.I)
T_TRIGGER = re.compile(r"\btrigger", re.I)
T_CONSUME = re.compile(r"\b(consum\w*|spend\w*|expend\w*|remov\w*|sacrific\w*)\b", re.I)
T_REQUIRE = re.compile(r"\b(requires?|per|while|against|if|for each)\b", re.I)
T_PRODUCE = re.compile(r"\b(gain\w*|grant\w*|creat\w*|leav\w*|generat\w*|inflict\w*|appl\w*|summon\w*|spawn\w*|"
                       r"caus\w*|build\w*|raises?|chance to)\b", re.I)


def load_mechanics():
    ms = json.loads(MECH_FILE.read_text())["mechanics"]
    for m in ms:
        for k in ("stat", "pob", "text", "exclude"):
            if m.get(k):
                m["_" + k] = re.compile(m[k], 0 if k in ("stat", "exclude") else re.I if k == "text" else 0)
    return ms


def _drop_parents(hits, ms_by_id):
    """hits: [(mech, start, end, ...)]; drop a parent mechanic's match that overlaps one of its children's."""
    out = []
    for h in hits:
        m = h[0]
        if any(o[0].get("parent") == m["id"] and o[1] < h[2] and h[1] < o[2] for o in hits):
            continue
        out.append(h)
    return out


def stat_role(sid, a, b):
    pre, post = sid[:a], sid[b:]
    if R_BLOCK.search(sid) and not R_BLOCK_NOT.search(sid):
        return "blocks"
    if R_TRIGGER.search(sid):
        return "triggers"
    if R_CONSUME.search(sid):
        return "consumes"
    if R_COND.search(pre):
        return "requires"
    if R_PRODUCE_PRE.search(pre) or R_PRODUCE_POST.search(post):
        return "produces"
    if R_SCALE.search(sid):
        return "scales"
    return "related"


def stat_links(sid, ms):
    """[(mechanic_id, role)] for one stat id."""
    hits = []
    for m in ms:
        if "_stat" not in m:
            continue
        for mt in m["_stat"].finditer(sid):
            win = sid[max(0, mt.start() - 10):mt.end() + 10]
            if "_exclude" in m and m["_exclude"].search(win):
                continue
            hits.append((m, mt.start(), mt.end()))
    hits = _drop_parents(hits, None)
    best = {}
    for m, a, b in hits:
        r = stat_role(sid, a, b)
        if m["id"] not in best or ROLES.index(r) < ROLES.index(best[m["id"]]):
            best[m["id"]] = r
    return sorted(best.items())


def pob_links(stat, ms):
    """Links from Path of Building's reading of a stat: conditions it needs, flags it sets."""
    out = []
    for cond in stat.get("conditions") or []:
        name = cond.split(":", 1)[-1]
        for m in ms:
            if "_pob" in m and m["_pob"].search(name):
                out.append((m["id"], "requires", cond))
    for pm in stat.get("pob_mods") or []:
        n = pm.get("name") or ""
        if ":" not in n or pm.get("type") != "FLAG":
            continue
        kind, name = n.split(":", 1)
        if kind not in ("Condition", "EnemyCondition"):
            continue
        for m in ms:
            if "_pob" in m and m["_pob"].search(name):
                role = "blocks" if re.match(r"Cannot|Never|Immune", name) else "produces"
                out.append((m["id"], role, n))
    return out


def text_links(text, ms):
    out = []
    for sent in re.split(r"(?<=[.!?])\s+|\n", text or ""):
        hits = []
        for m in ms:
            if "_text" not in m:
                continue
            for mt in m["_text"].finditer(sent):
                win = sent[max(0, mt.start() - 10):mt.end() + 10]
                if m["id"] == "charge" and re.search(r"Flask|Charm", win):
                    continue
                hits.append((m, mt.start(), mt.end()))
        hits = _drop_parents(hits, None)
        for m, a, b in hits:
            near = sent[max(0, a - 60):b + 30]  # verbs close to the mechanic's own words
            before = sent[max(0, a - 20):a]
            if T_BLOCK.search(near):
                r = "blocks"
            elif T_TRIGGER.search(near):
                r = "triggers"
            elif T_CONSUME.search(near):
                r = "consumes"
            elif T_REQUIRE.search(before):
                r = "requires"
            elif T_PRODUCE.search(near):
                r = "produces"
            elif T_REQUIRE.search(near):
                r = "requires"
            else:
                r = "related"
            out.append((m["id"], r, sent.strip()))
    return out


# ---------------------------------------------------------------- entities
def entities():
    """Yield dicts: type, id, name, detail, stats [(stat_id, line_text)], text, unread_lines [(i, text)]."""
    for g in read_jsonl(DATA / "skills" / "actives.jsonl"):
        sids = {}
        for ss in g.get("stat_sets") or []:
            for sid in (ss.get("constant_stats") or {}):
                sids[sid] = None
        yield {"type": "skill", "id": g["id"], "name": g["name"], "detail": ",".join(g.get("gem_tags") or []),
               "stats": list(sids.items()), "text": g.get("description") or ""}
    for g in read_jsonl(DATA / "skills" / "gem_levels.jsonl"):
        pass  # per-level stats are numbers on the same stat ids as constant stats; constant stats carry the flags
    lvl = defaultdict(set)
    for r in read_jsonl(DATA / "skills" / "gem_levels.jsonl"):
        for ss in (r.get("stat_sets") or {}).values():
            lvl[r["gem_id"]].update((ss.get("stats") or {}).keys())
    for s in read_jsonl(DATA / "skills" / "supports.jsonl"):
        sids = {e["id"]: None for e in s.get("effect_stats") or []}
        for sid in lvl.get(s["id"], ()):
            sids.setdefault(sid, None)
        yield {"type": "support", "id": s["id"], "name": s["name"], "detail": ",".join(s.get("gem_tags") or []),
               "stats": list(sids.items()), "text": s.get("support_text") or ""}
    for n in read_jsonl(DATA / "tree" / "nodes.jsonl"):
        if not n.get("stats"):
            continue
        kind = "ascendancy" if n.get("ascendancy") else n.get("kind")
        lines = n["stats"]
        sv = [(v["id"], lines[v["line"]] if v["line"] < len(lines) else None) for v in n.get("stat_values") or []]
        unread = [(i, lines[i]) for i in n.get("pob_unread") or [] if i < len(lines)]
        yield {"type": "node", "id": n["id"], "name": n["name"], "detail": n.get("ascendancy") or n.get("kind"),
               "node_kind": n.get("kind"), "stats": sv, "text": "", "lines": lines, "unread": unread,
               "mapped_lines": {v["line"] for v in n.get("stat_values") or []}, "kind_": kind}
    for i, u in enumerate(read_jsonl(DATA / "uniques" / "uniques.jsonl")):
        sv = []
        for part in ("implicit", "explicit"):
            lines = u.get(part + "s") or []
            for v in u.get(part + "_stats") or []:
                sv.append((v["id"], lines[v["line"]] if v["line"] < len(lines) else None))
        lines = u.get("explicits") or []
        unread = [(j, lines[j]) for j in u.get("pob_unread") or [] if j < len(lines)] if isinstance(u.get("pob_unread"), list) else []
        yield {"type": "unique", "id": f"{u['name']}#{i}", "name": u["name"], "detail": u.get("slot"),
               "stats": sv, "text": "", "lines": lines, "unread": unread,
               "mapped_lines": {v["line"] for v in u.get("explicit_stats") or []}}


def build(write=True):
    """Generate the links and research queue; write=False returns the file contents (for check.py)."""
    ms = load_mechanics()
    stats = {s["id"]: s for s in read_jsonl(DATA / "stats.jsonl")}
    cache = {}
    links, queue = [], []
    for e in entities():
        seen = set()

        def add(mech, role, source, evidence, line=None):
            key = (mech, role, evidence)
            if key in seen:
                return
            seen.add(key)
            row = {"mechanic": mech, "role": role, "type": e["type"], "id": e["id"], "name": e["name"],
                   "detail": e.get("detail"), "source": source, "evidence": evidence}
            if line:
                row["line"] = line
            links.append(row)

        linked_lines = set()
        for sid, line in e["stats"]:
            if sid not in cache:
                st = stats.get(sid, {})
                cache[sid] = ([(m, r, "stat", sid) for m, r in stat_links(sid, ms)] +
                              [(m, r, "pob", ev) for m, r, ev in pob_links(st, ms)])
            for m, r, src, ev in cache[sid]:
                add(m, r, src, ev if src == "stat" else f"{sid} ({ev})", line)
                if line:
                    linked_lines.add(line)
        if e["text"]:
            for m, r, sent in text_links(e["text"], ms):
                add(m, r, "text", sent)
        # research queue: ascendancy/keystone/notable and unique lines with no mechanic link that PoB does not read
        if e["type"] in ("node", "unique"):
            is_asc = e["type"] == "node" and e["detail"] != e.get("node_kind")
            if e["type"] == "node" and not is_asc and e.get("node_kind") not in ("notable", "keystone"):
                continue
            layered = {line for sid, line in e["stats"] if line and stats.get(sid, {}).get("kind", "other") != "other"}
            for i, line in e.get("unread") or []:
                if line in linked_lines or line in layered or re.match(r"Grants Skill|Selected Alt Variant", line):
                    continue
                tl = text_links(line, ms)
                for m, r, sent in tl:
                    add(m, r, "text", sent, line)
                queue.append({"type": e["type"], "id": e["id"], "name": e["name"], "detail": e.get("detail"),
                              "line": line, "mechanics": sorted({m for m, _, _ in tl})})
    links.sort(key=lambda r: (r["mechanic"], ROLES.index(r["role"]), r["type"], r["name"], r["evidence"]))
    queue.sort(key=lambda r: (r["type"], str(r["detail"]), r["name"], r["line"]))
    files = {name: "".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for r in rows)
             for name, rows in (("links.jsonl", links), ("research-queue.jsonl", queue))}
    if not write:
        return files
    OUT.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (OUT / name).write_text(text, encoding="utf-8")
    by_m = defaultdict(int)
    for r in links:
        by_m[r["mechanic"]] += 1
    print(f"{len(links)} links over {len(by_m)} mechanics; {len(queue)} lines in the research queue")
    print(f"wrote {OUT.relative_to(ROOT)}/links.jsonl, research-queue.jsonl")


# ---------------------------------------------------------------- queries
def load_links():
    f = OUT / "links.jsonl"
    if not f.exists():
        sys.exit("no data/synergy/links.jsonl: run  python3 -I scripts/synergy.py build")
    return list(read_jsonl(f))


def find_mech(ms, q):
    q = q.lower().strip()
    for m in ms:
        if q in (m["id"], m["name"].lower(), m["name"].lower().rstrip("s")):
            return m
    cands = [m for m in ms if q in m["id"] or q in m["name"].lower()]
    if len(cands) == 1:
        return cands[0]
    sys.exit(f"no mechanic {q!r}; candidates: {', '.join(m['name'] for m in cands) or 'none'} (list: synergy.py mechanics)")


def family(ms, mid):
    """The mechanic plus its children (Infusion -> Fire/Cold/Lightning Infusion) and its parent."""
    out = {mid} | {m["id"] for m in ms if m.get("parent") == mid}
    par = next((m.get("parent") for m in ms if m["id"] == mid), None)
    if par:
        out.add(par)
    return out


def wiki_notes(name):
    if not WIKI.exists():
        return []
    return [w for w in read_jsonl(WIKI) if w.get("page") == name or name in (w.get("mentions") or [])]


def patch_lines(names, limit=6):
    """Lines of the newest patch notes that name any of these (the notes override the data until a rebuild)."""
    files = sorted((SRC / "patch-notes").glob("*.md"), key=lambda p: [int(x) for x in re.findall(r"\d+", p.stem)])
    if not files:
        return None, []
    f = files[-1]
    pats = [re.compile(r"\b" + re.escape(n) + r"\b", re.I) for n in names]
    hits = [(i, l.strip()) for i, l in enumerate(f.read_text(encoding="utf-8").splitlines(), 1)
            if any(p.search(l) for p in pats)]
    return f, hits[:limit] + ([(None, f"... {len(hits) - limit} more lines")] if len(hits) > limit else [])


def print_patch(names):
    f, hits = patch_lines(names)
    if hits:
        print(f"\n== {f.relative_to(ROOT)} (overrides the data until it is rebuilt from that patch)")
        for i, l in hits:
            print(f"  {i or '':>5} {l[:200]}")


def curated_for(names):
    if not CURATED.exists():
        return []
    return [c for c in read_jsonl(CURATED) if set(names) & {p.get("name") for p in c.get("chain") or []}]


def best_evidence(rows):
    """One line per entity: the game line if known, else a skill sentence, else the stat id."""
    for src in ("line", "text", "stat", "pob"):
        for r in rows:
            if src == "line" and r.get("line"):
                return r["line"]
            if r["source"] == src:
                return r["evidence"]
    return rows[0]["evidence"]


def grouped(rows):
    """Collapse rows to one per entity, and identical tree nodes (same name and text) to one with a count."""
    by_ent = defaultdict(list)
    for r in rows:
        by_ent[(r["type"], r["id"])].append(r)
    out = defaultdict(lambda: {"n": 0})
    for (t, _), rs in by_ent.items():
        r0 = rs[0]
        ev = " ".join(best_evidence(rs).split())
        key = (t, r0["name"], r0.get("detail"), ev)
        g = out[key]
        g.update(type=t, name=r0["name"], detail=r0.get("detail"), evidence=ev,
                 sources=sorted({r["source"] for r in rs}))
        g["n"] += 1
    return list(out.values())


def fmt(g):
    d = f" [{g['detail']}]" if g.get("detail") and g["type"] in ("node", "unique") else ""
    n = f" x{g['n']}" if g["n"] > 1 else ""
    ev = g["evidence"] if len(g["evidence"]) <= 110 else g["evidence"][:107] + "..."
    return f"{g['type']:8} {g['name']}{d}{n}: {ev}  ({'+'.join(g['sources'])})"


def node_order(g):
    """Ascendancy nodes first, then keystones, notables, small nodes; then by name."""
    d = g.get("detail") if g["type"] == "node" else None
    rank = 3 if d == "small" else 2 if d == "notable" else 1 if d == "keystone" else 0
    return (rank, g["name"])


COUNTER = {  # what to look for when the skill has this role
    "produces": ["requires", "consumes", "scales", "triggers"],
    "consumes": ["produces", "scales"],
    "requires": ["produces", "scales"],
    "triggers": ["produces", "scales"],
    "scales": ["produces", "requires", "consumes"],
}


def cmd_skill(name, top=8, types=None):
    ms, links = load_mechanics(), load_links()
    own = [r for r in links if r["type"] in ("skill", "support") and r["name"].lower() == name.lower()]
    gems = {g["name"].lower(): g["name"] for f in ("actives", "supports")
            for g in read_jsonl(DATA / "skills" / f"{f}.jsonl")}
    if name.lower() not in gems:
        sys.exit(f"no gem named {name!r} (exact gem name; grep data/skills/actives.jsonl)")
    name = gems[name.lower()]
    print(f"{name}: mechanics it touches (derived; check the exact text)\n")
    if not own:
        print("  none found by the rules: its damage scales through the layers in docs/scaling.md only,"
              " or it uses a mechanic not in sources/synergy/mechanics.json")
    by_mech = defaultdict(set)
    for r in own:
        if r["role"] in ("related", "blocks"):
            continue
        by_mech[r["mechanic"]].add(r["role"])
        print(f"  {r['role']:9} {r['mechanic']:18} {r['evidence'][:100]}  ({r['source']})")
    blocks = [r for r in own if r["role"] == "blocks"]
    for r in blocks:
        print(f"  blocks    {r['mechanic']:18} {r['evidence'][:100]}  ({r['source']})")
    for mech, roles in sorted(by_mech.items()):
        fam = family(ms, mech)
        want = sorted({w for ro in roles for w in COUNTER.get(ro, [])}, key=ROLES.index)
        print(f"\n== {mech} (skill {', '.join(sorted(roles))}) -> look for: {', '.join(want)}")
        for role in want:
            rows = [r for r in links if r["mechanic"] in fam and r["role"] == role and r["name"] != name
                    and (not types or r["type"] in types)]
            if not rows:
                continue
            byt = defaultdict(list)
            for r in rows:
                byt[r["type"]].append(r)
            print(f"  -- {role} ({ROLE_WORDS[role]}): {len(rows)}")
            for t in ("node", "unique", "support", "skill"):
                rs = grouped(byt.get(t) or [])
                rs.sort(key=node_order)
                for r in rs[:top]:
                    print("     " + fmt(r))
                if len(rs) > top:
                    print(f"     ... {len(rs) - top} more {t}s (synergy.py mechanic {mech})")
    print_patch([name])
    notes = wiki_notes(name)
    if notes:
        print("\n== poe2wiki interaction notes (community-written; check in game)")
        for w in notes:
            print(f"  [{w['page']}] {w['text'][:400]}\n    {w['url']}")
    cur = curated_for([name])
    if cur:
        print("\n== curated synergies")
        for c in cur:
            print(f"  {c['title']} ({c.get('status')}, {c.get('patch')}): {c['how'][:160]}\n    {c.get('source')}")


def cmd_mechanic(q, top=25):
    ms, links = load_mechanics(), load_links()
    m = find_mech(ms, q)
    fam = {m["id"]} | {x["id"] for x in ms if x.get("parent") == m["id"]}
    rows = [r for r in links if r["mechanic"] in fam]
    print(f"{m['name']} ({m['kind']}): {len(rows)} links{' incl. ' + ', '.join(sorted(fam - {m['id']})) if len(fam) > 1 else ''}")
    for role in ROLES:
        rs = [r for r in rows if r["role"] == role]
        if not rs:
            continue
        print(f"\n== {role}: {ROLE_WORDS[role]} ({len(rs)})")
        byt = defaultdict(list)
        for r in rs:
            byt[r["type"]].append(r)
        for t in ("skill", "support", "node", "unique"):
            r2 = grouped(byt.get(t) or [])
            r2.sort(key=node_order)
            for r in r2[:top]:
                print("  " + fmt(r))
            if len(r2) > top:
                print(f"  ... {len(r2) - top} more {t}s")
    cur = [c for c in (read_jsonl(CURATED) if CURATED.exists() else [])
           if fam & {p.get("mechanic") for p in c.get("chain") or []}]
    if cur:
        print("\n== curated")
        for c in cur:
            print(f"  {c['title']} ({c.get('status')}, {c.get('patch')}): {c.get('source')}")
    print_patch([m["name"]])
    for w in [w for w in (read_jsonl(WIKI) if WIKI.exists() else []) if w.get("mechanic") in fam]:
        print(f"\n== poe2wiki {w['page']}: {w['text'][:600]}\n  {w['url']}")


def cmd_asc(asc, top=6):
    ms, links = load_mechanics(), load_links()
    nodes = [r for r in links if r["type"] == "node" and (r.get("detail") or "").lower() == asc.lower()]
    if not nodes:
        sys.exit(f"no ascendancy {asc!r} with links (names as in data/tree/classes.json)")
    asc = nodes[0]["detail"]
    skills = [r for r in links if r["type"] in ("skill", "support")]
    by_node = defaultdict(list)
    for r in nodes:
        if r["role"] != "related":
            by_node[r["name"]].append(r)
    print(f"{asc}: nodes that touch a mechanic, and skills or supports on the other side (derived)\n")
    for node, rs in sorted(by_node.items()):
        print(f"== {node}")
        shown, fed = set(), set()
        for r in rs:
            text = " ".join((r.get("line") or r["evidence"]).split())
            if (r["role"], r["mechanic"], text) in shown:
                continue
            shown.add((r["role"], r["mechanic"], text))
            print(f"   {r['role']:9} {r['mechanic']:18} {text[:90]}")
        for r in rs:
            if (r["role"], r["mechanic"]) in fed:
                continue
            fed.add((r["role"], r["mechanic"]))
            want = COUNTER.get(r["role"], [])
            fam = family(ms, r["mechanic"])
            feed = sorted({s["name"] for s in skills if s["mechanic"] in fam and s["role"] in want})
            if feed:
                more = f" (+{len(feed) - top})" if len(feed) > top else ""
                print(f"     {r['mechanic']} ({' or '.join(want)}) <- {', '.join(feed[:top])}{more}")
    q = [x for x in load_queue() if x["type"] == "node" and x.get("detail") == asc]
    if q:
        print(f"\nResearch queue for {asc} ({len(q)} lines no rule or Path of Building explains):")
        for x in q:
            print(f"   {x['name']}: {x['line']}")


def load_queue():
    f = OUT / "research-queue.jsonl"
    return list(read_jsonl(f)) if f.exists() else []


def cmd_queue(args):
    q = load_queue()
    asc = args[args.index("--asc") + 1] if "--asc" in args else None
    kind = args[args.index("--kind") + 1] if "--kind" in args else None
    for x in q:
        if asc and (x.get("detail") or "").lower() != asc.lower():
            continue
        if kind and (x["type"] if kind == "unique" else x.get("detail")) != kind:
            continue
        print(f"{x['type']:7} {x.get('detail') or '':22} {x['name']}: {x['line']}")
    counts = defaultdict(int)
    for x in q:
        counts["unique" if x["type"] == "unique" else ("ascendancy" if x.get("detail") not in ("notable", "keystone") else x["detail"])] += 1
    print(f"\n{len(q)} lines: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())), file=sys.stderr)


def cmd_mechanics():
    ms, links = load_mechanics(), load_links()
    c = defaultdict(lambda: defaultdict(int))
    for r in links:
        c[r["mechanic"]][r["role"]] += 1
    print(f"{'mechanic':20} {'kind':9} " + " ".join(f"{r[:8]:>8}" for r in ROLES[:-1]))
    for m in ms:
        print(f"{m['id']:20} {m['kind']:9} " + " ".join(f"{c[m['id']][r]:>8}" for r in ROLES[:-1]))


# ---------------------------------------------------------------- database (loaded by scripts/db.py build)
SCHEMA = """
CREATE TABLE mechanics (id TEXT PRIMARY KEY, name TEXT, kind TEXT, parent TEXT);
CREATE TABLE synergy_links (mechanic TEXT REFERENCES mechanics, role TEXT, type TEXT, entity_id TEXT, name TEXT,
  detail TEXT, source TEXT, evidence TEXT, line TEXT);  -- derived: candidates, not game truth
CREATE TABLE synergy_queue (type TEXT, entity_id TEXT, name TEXT, detail TEXT, line TEXT);
CREATE INDEX i_synergy_links ON synergy_links(mechanic, role);
CREATE INDEX i_synergy_links_name ON synergy_links(name);
"""
LINKS = [
    ("synergy links to unknown mechanics",
     "SELECT DISTINCT mechanic FROM synergy_links WHERE mechanic NOT IN (SELECT id FROM mechanics)", "error"),
    ("mechanics with no links (rule matches nothing)",
     "SELECT id FROM mechanics WHERE id NOT IN (SELECT mechanic FROM synergy_links)", "warn"),
]
COVERAGE = [
    ("ascendancy lines Path of Building reads or a mechanic rule links",
     "SELECT COUNT(*) FROM node_lines l JOIN nodes n ON n.id = l.node_id WHERE n.ascendancy IS NOT NULL AND n.ascendancy != '' "
     "AND l.text NOT LIKE 'Grants Skill%' AND NOT EXISTS (SELECT 1 FROM synergy_queue q WHERE q.type = 'node' AND q.entity_id = l.node_id AND q.line = l.text)",
     "SELECT COUNT(*) FROM node_lines l JOIN nodes n ON n.id = l.node_id WHERE n.ascendancy IS NOT NULL AND n.ascendancy != '' "
     "AND l.text NOT LIKE 'Grants Skill%'"),
    ("keystone lines Path of Building reads or a mechanic rule links",
     "SELECT COUNT(*) FROM node_lines l JOIN nodes n ON n.id = l.node_id WHERE n.kind = 'keystone' "
     "AND NOT EXISTS (SELECT 1 FROM synergy_queue q WHERE q.type = 'node' AND q.entity_id = l.node_id AND q.line = l.text)",
     "SELECT COUNT(*) FROM node_lines l JOIN nodes n ON n.id = l.node_id WHERE n.kind = 'keystone'"),
]


def load_db(con):
    """Called by scripts/db.py build() after its own load(); adds the synergy tables."""
    if not (OUT / "links.jsonl").exists():
        return
    con.executescript(SCHEMA)
    con.executemany("INSERT INTO mechanics VALUES (?,?,?,?)",
                    [(m["id"], m["name"], m["kind"], m.get("parent")) for m in load_mechanics()])
    con.executemany("INSERT INTO synergy_links VALUES (?,?,?,?,?,?,?,?,?)",
                    [(r["mechanic"], r["role"], r["type"], r["id"], r["name"], r.get("detail"), r["source"],
                      r["evidence"], r.get("line")) for r in load_links()])
    con.executemany("INSERT INTO synergy_queue VALUES (?,?,?,?,?)",
                    [(x["type"], x["id"], x["name"], x.get("detail"), x["line"]) for x in load_queue()])


def main():
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
        return
    cmd = a[0]
    if cmd == "build":
        build()
    elif cmd == "skill" and len(a) > 1:
        cmd_skill(a[1], types=set(a[a.index("--types") + 1].split(",")) if "--types" in a else None)
    elif cmd == "mechanic" and len(a) > 1:
        cmd_mechanic(a[1])
    elif cmd == "asc" and len(a) > 1:
        cmd_asc(a[1])
    elif cmd == "queue":
        cmd_queue(a[1:])
    elif cmd == "mechanics":
        cmd_mechanics()
    else:
        print(__doc__)
        sys.exit(2)


if __name__ == "__main__":
    main()
