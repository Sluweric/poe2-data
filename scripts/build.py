#!/usr/bin/env python3
"""Normalize raw/<label>/ into data/ (JSONL, one entity per line) and indexes/.

Usage: python3 -I scripts/build.py <label>
Never hand-edit data/ or indexes/: change this script and re-run it.
"""
import json, re, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from common import clean, derive_tags, read_jsonl, write_jsonl, write_json  # noqa: E402
from stattext import Translator, classify, classify_pob  # noqa: E402

LABEL = sys.argv[1] if len(sys.argv) > 1 else (ROOT / "VERSION").read_text().split()[0]
RAW = ROOT / "raw" / LABEL
DATA = ROOT / "data"
IDX = ROOT / "indexes"


def load(rel):
    return json.loads((RAW / rel).read_text(encoding="utf-8"))


_TRANS = None


def stat_values(lines, context="global"):
    """Map displayed lines to game stat ids: [{"line": i, "id", "min", "max"}]. Lines that no template
    fits are skipped; a line PoB split in two is tried joined with the next one. context: see Translator.match."""
    global _TRANS
    if _TRANS is None:
        _TRANS = Translator(RAW / "repoe" / "stat_translations")
        _TRANS.known = frozenset(st["id"] for m in load("repoe/mods.json").values() for st in m.get("stats") or [])
    out, skip = [], False
    for i, line in enumerate(lines):
        if skip:
            skip = False; continue
        hit = _TRANS.match(line, context)
        if hit is None and i + 1 < len(lines):
            hit = _TRANS.match(line + " " + lines[i + 1], context)
            skip = hit is not None
        for h in hit or []:
            out.append({"line": i, **h, **({"span": 2} if skip else {})})  # span 2: text continues on line i+1
    return out


# ---------------------------------------------------------------- tree
def pob_class_variants():
    """Class-specific node variants from PoB's tree (node is replaced for that class/ascendancy)."""
    path = RAW / "pob-src" / "tree.json"
    if not path.exists():
        return {}
    t = json.loads(path.read_text(encoding="utf-8"))
    out = {}
    for nid, n in t["nodes"].items():
        opts = n.get("options") if isinstance(n, dict) else None
        if isinstance(opts, dict):
            v = {cl: {"name": clean(o.get("name", "")), "stats": [clean(x) for x in o.get("stats", [])]}
                 for cl, o in opts.items() if "stats" in o}
            if v:
                out[str(nid)] = v
    return out


_POB = None


def pob_unread(lines):
    """Indexes of lines Path of Building cannot (fully) read: its DPS/defence numbers leave them out."""
    global _POB
    if _POB is None:
        _POB = pob_lines()
    if not _POB:
        return []
    return [i for i, l in enumerate(lines) if l in _POB and (not _POB[l]["mods"] or _POB[l].get("extra"))]


def ggg_class_variants(g):
    """Class-specific node replacements from GGG's own export (1.0+: classes[].overridePairs -> skillOverrides)."""
    out = {}
    so = g.get("skillOverrides") or {}
    for c in g["classes"]:
        for base, repl in (c.get("overridePairs") or {}).items():
            o = so.get(str(repl))
            if o and "stats" in o:
                out.setdefault(str(base), {})[c["name"]] = {"name": clean(o.get("name", "")),
                                                            "stats": [clean(x) for x in o["stats"]]}
    return out


def build_tree():
    g = load("ggg/data.json")
    # GGG's export carries class variants since 1.0; older exports need PoB's tree.json
    variants = ggg_class_variants(g) or pob_class_variants()
    classes = g["classes"]
    nodes = g["nodes"]
    asc_names = {}
    for c in classes:
        for a in c.get("ascendancies") or []:
            if a:
                asc_names[a["id"]] = {"name": a["name"], "class": c["name"]}
    adj = defaultdict(set)
    for nid, n in nodes.items():
        for o in n.get("out", []):
            adj[nid].add(str(o)); adj[str(o)].add(nid)
        for i in n.get("in", []):
            adj[nid].add(str(i)); adj[str(i)].add(nid)
    out = []
    start_of = {}
    for nid, n in nodes.items():
        if nid == "root":
            continue
        kind = "small"
        if "classStartIndex" in n: kind = "class_start"
        elif n.get("isAscendancyStart"): kind = "ascendancy_start"
        elif n.get("isKeystone"): kind = "keystone"
        elif n.get("isJewelSocket"): kind = "jewel_socket"
        elif n.get("isMastery"): kind = "mastery"
        elif n.get("isGenericAttribute"): kind = "attribute"
        elif n.get("isNotable"): kind = "notable"
        stats = [clean(s) for s in n.get("stats", [])]
        rec = {
            "id": nid, "name": clean(n.get("name", "")), "kind": kind,
            "stats": stats, "stat_values": stat_values(stats), "tags": derive_tags(" ".join(stats)),
            **({"pob_unread": pob_unread(stats)} if pob_unread(stats) else {}),
            "links": sorted(adj[nid] - {"root"}, key=int),
        }
        if "classStartIndex" in n:
            rec["class_start_for"] = [classes[i]["name"] for i in n["classStartIndex"]]
            for i in n["classStartIndex"]:
                start_of[classes[i]["name"]] = nid
        if n.get("ascendancyId"):
            rec["ascendancy"] = asc_names.get(n["ascendancyId"], {}).get("name", n["ascendancyId"])
        for k_src, k_dst in [("isMultipleChoice", "multiple_choice"), ("isMultipleChoiceOption", "choice_option"),
                             ("multipleChoiceParent", "choice_parent"), ("isFree", "free"),
                             ("isBlighted", "anoint_only"), ("recipe", "anoint_recipe"),
                             ("unlockConstraint", "unlock_constraint"), ("flavourText", "flavour"),
                             ("grantedStrength", "grants_str"), ("grantedDexterity", "grants_dex"),
                             ("grantedIntelligence", "grants_int"), ("grantedPassivePoints", "grants_passive_points"),
                             ("weaponPassivePointsGranted", "grants_weapon_set_points"),
                             ("keystonesInRadius", "keystones_in_radius")]:
            if k_src in n:
                v = n[k_src]
                if k_src == "flavourText": v = " ".join(v)
                if k_src == "keystonesInRadius": v = [str(x) for x in v]
                rec[k_dst] = v
        if n.get("variantEffects"):
            # multiple-choice variant notable (e.g. Implanted Gems): one of these stat sets applies
            rec["variant_effects"] = [{"stats": [clean(x) for x in v.get("stats", [])]} for v in n["variantEffects"]]
            for v in rec["variant_effects"]:
                v["stat_values"] = stat_values(v["stats"])
        if n.get("grantedSkill"):
            gs = n["grantedSkill"]
            rec["grants_skill"] = clean(gs.get("typeLine") or gs.get("baseType") or gs.get("name") or "")
        if nid in variants:
            # e.g. Witch sees "Power of the Dead" here instead of "Elemental Force" (source: PoB tree.json)
            rec["class_variants"] = variants[nid]
            for v in variants[nid].values():
                v["stat_values"] = stat_values(v["stats"])
                v["tags"] = derive_tags(" ".join(v["stats"]))
        rec["xy"] = [round(n.get("x", 0)), round(n.get("y", 0))]
        out.append(rec)
    out.sort(key=lambda r: int(r["id"]))
    write_jsonl(DATA / "tree" / "nodes.jsonl", out)
    # adjacency for the main tree and ascendancies (anoint-only nodes are not reachable)
    graph = {r["id"]: r["links"] for r in out if not r.get("anoint_only")}
    write_json(DATA / "tree" / "graph.json", graph, indent=None)
    cls = []
    for i, c in enumerate(classes):
        cls.append({
            "index": i, "name": c["name"], "start_node": start_of.get(c["name"]),
            "base_attributes": {"str": c["base_str"], "dex": c["base_dex"], "int": c["base_int"]},
            "ascendancies": [
                {"id": a["id"], "name": a["name"],
                 "start_node": next((r["id"] for r in out if r["kind"] == "ascendancy_start"
                                     and r.get("ascendancy") == a["name"]), None) if a["name"] else None}
                for a in (c.get("ascendancies") or []) if a],
        })
    write_json(DATA / "tree" / "classes.json", cls)
    overrides = [{"id": k, "node_id": v.get("id"), "name": clean(v.get("name", "")),
                  "stats": [clean(s) for s in v.get("stats", [])]} for k, v in g["skillOverrides"].items()]
    write_jsonl(DATA / "tree" / "overrides.jsonl", overrides)
    write_json(DATA / "tree" / "meta.json", {"jewel_slots": [str(x) for x in g["jewelSlots"]],
                                               "node_count": len(out), "source": "grindinggear/poe2-skilltree-export"})
    # stat -> nodes index (notables, keystones, smalls)
    idx = defaultdict(list)
    for r in out:
        if r["kind"] in ("class_start", "mastery") or r.get("anoint_only"):
            continue
        for t in r["tags"]:
            idx[t].append(r["id"])
    write_json(IDX / "tree-tag-to-nodes.json", dict(sorted(idx.items())), indent=None)
    return out


# ---------------------------------------------------------------- skills
def expr(tokens):
    return tokens or []


def type_match(tokens, types):
    """PoB calcLib.doesTypeExpressionMatch: tokens are RPN with AND/OR/NOT."""
    st = []
    for t in tokens:
        if t == "OR":
            b = st.pop() if st else False; a = st.pop() if st else False; st.append(a or b)
        elif t == "AND":
            b = st.pop() if st else False; a = st.pop() if st else False; st.append(a and b)
        elif t == "NOT":
            st.append(not (st.pop() if st else False))
        else:
            st.append(t in types)
    return any(st)


def build_skills():
    gems = load("repoe/skill_gems.json")
    skills = load("repoe/skills.json")
    gem_tags = load("repoe/gem_tags.json")
    pob = {v["gameId"]: v for v in load("pob/Gems.json").values()}
    actives, supports, dropped, level_rows = [], [], [], []
    req_table = gem_level_requirements()
    for gid, g in gems.items():
        name = g["base_item"]["display_name"]
        # PoB lists only gems a player can obtain; the rest are unused/placeholder. PoB's gem list can lag a patch
        # (1.0: Duelist/Shadow skills missing), so a gem the game lets you cut from an uncut gem (crafting_level)
        # is kept too, flagged pob_listed: false.
        if gid not in pob and (not g.get("crafting_level") or name.startswith("[") or name == "Coming Soon"):
            dropped.append(name); continue
        pg = pob.get(gid, {})
        granted = g.get("grants_skills") or []
        sk = skills.get(granted[0], {}) if granted else {}
        rec = {
            "id": gid.split("/")[-1], "name": name, "gem_type": g["gem_type"], "color": g.get("color"),
            "gem_tags": [clean(gem_tags.get(t) or t) for t in g.get("tags", []) if t not in ("grants_active_skill",)],
            "requirement_weights": g.get("requirement_weights"),
            "crafting_level": g.get("crafting_level"), "crafting_types": g.get("crafting_types"),
            "granted_skills": granted,
            "family": pg.get("gemFamily"), "tier": pg.get("Tier"), "max_level": pg.get("naturalMaxLevel"),
        }
        if not pg:
            rec["pob_listed"] = False
        if g["gem_type"] == "support":
            sg = sk.get("support_gem") or {}
            rec.update({
                "support_text": clean(g.get("support_text") or ""),
                "lineage": bool(g.get("is_lineage")),
                "allowed_types": sg.get("allowed_types") or [],
                "excluded_types": sg.get("excluded_types") or [],
                "added_types": sg.get("added_types") or [],
                "supports_gems_only": sg.get("supports_gems_only"),
                "cost_multiplier": (sk.get("static") or {}).get("cost_multiplier"),
                "effects": support_effects(sk),
                "effect_stats": support_stats(sk),
            })
            supports.append(rec)
        else:
            act = sk.get("active_skill") or {}
            rec.update({
                "description": clean(act.get("description", "")),
                "skill_types": act.get("types") or [],
                "minion_types": act.get("minion_types") or [],
                "weapon_restrictions": act.get("weapon_restrictions") or [],
                "cast_time_ms": sk.get("cast_time"),
                "costs_static": (sk.get("static") or {}).get("costs"),
                "levels": level_summary(sk),
                "stat_sets": [x for gs in granted for x in stat_set_static(skills.get(gs, {}))],
                "sub_skills": [s for s in granted[1:]],
            })
            actives.append(rec)
            level_rows += gem_level_rows(rec, [skills.get(gs, {}) for gs in granted], req_table)
    actives.sort(key=lambda r: r["name"]); supports.sort(key=lambda r: r["name"])
    write_jsonl(DATA / "skills" / "actives.jsonl", actives)
    write_jsonl(DATA / "skills" / "supports.jsonl", supports)
    level_rows.sort(key=lambda r: (r["gem"], r["level"]))
    write_jsonl(DATA / "skills" / "gem_levels.jsonl", level_rows)
    write_json(DATA / "skills" / "gem_level_requirements.json",
               {"source": "PathOfBuilding-PoE2 src/Data/Skills/act_int.lua (levelRequirement, most common per gem level)",
                "character_level_by_gem_level": req_table})
    write_json(DATA / "skills" / "excluded_gems.json", sorted(set(dropped)))
    write_json(DATA / "skills" / "skill_types.json", load("repoe/active_skill_types.json"))
    write_json(DATA / "skills" / "gem_tags.json", {k: clean(v or k) for k, v in gem_tags.items()})
    # support compatibility (PoB rules: excluded first, then allowed; minion types also count for allowed)
    compat = {}
    for a in actives:
        types = set(a["skill_types"]); mtypes = set(a["minion_types"])
        ok = []
        for s in supports:
            if s["excluded_types"] and type_match(s["excluded_types"], types):
                continue
            if s["allowed_types"] and not type_match(s["allowed_types"], types | mtypes):
                continue
            ok.append(s["name"])
        compat[a["name"]] = ok
    write_json(IDX / "support-compat.json", compat, indent=None)
    by_type = defaultdict(list)
    for a in actives:
        for t in a["skill_types"]:
            by_type[t].append(a["name"])
    write_json(IDX / "skill-type-to-actives.json", dict(sorted(by_type.items())), indent=None)
    by_tag = defaultdict(list)
    for a in actives + supports:
        for t in a["gem_tags"]:
            by_tag[t].append(a["name"])
    write_json(IDX / "gem-tag-to-gems.json", dict(sorted(by_tag.items())), indent=None)
    return actives, supports


def stat_lines(block):
    st = (block or {}).get("stat_text") or {}
    return [clean(v) for v in st.values() if v]


def support_effects(sk):
    lines = []
    for ss in sk.get("stat_sets") or []:
        lines += stat_lines(ss.get("static"))
        pl = ss.get("per_level") or {}
        if pl:
            first = sorted(pl, key=int)[0]
            lines += stat_lines(pl[first])
    return lines


def set_label(ss):
    label = ss.get("label")
    if isinstance(label, list):
        label = next((x for x in label if isinstance(x, str)), None)
    return label or ss.get("id")


def support_stats(sk):
    """Support effects as stat ids with values (static stats, then the first level's values)."""
    out = []
    for ss in sk.get("stat_sets") or []:
        static = (ss.get("static") or {}).get("stats") or []
        pl = ss.get("per_level") or {}
        first = pl[sorted(pl, key=int)[0]] if pl else {}
        lv = first.get("stats") or []
        for i, st in enumerate(static):
            v = st.get("value")
            if v is None and i < len(lv) and lv[i]:
                v = lv[i].get("value")
            if v is not None:
                out.append({"id": st["id"], "value": v})
    return out


def stat_set_static(sk):
    """Per stat set: crit chance (%), and stats whose value does not change with level."""
    out = []
    for ss in sk.get("stat_sets") or []:
        st = ss.get("static") or {}
        rec = {"label": set_label(ss)}
        if st.get("crit_chance") is not None:
            rec["crit_chance"] = st["crit_chance"] / 100
        if st.get("damage_multiplier") is not None:
            rec["attack_damage_pct"] = st["damage_multiplier"]
        rec["constant_stats"] = {x["id"]: x["value"] for x in st.get("stats") or [] if x.get("value") is not None}
        out.append(rec)
    return out


def gem_level_requirements():
    """Gem level -> character level requirement. PoB lists it per skill per level; it is one shared table."""
    from collections import Counter
    p = RAW / "pob-src" / "Data" / "Skills" / "act_int.lua"
    if not p.exists():
        return {}
    seen = defaultdict(Counter)
    for lvl, req in re.findall(r"\[(\d+)\] = \{[^\n]*?levelRequirement = (\d+)", p.read_text(encoding="utf-8")):
        seen[int(lvl)][int(req)] += 1
    return {str(lvl): c.most_common(1)[0][0] for lvl, c in sorted(seen.items())}


def gem_level_rows(rec, sks, req_table):
    """One row per gem level: requirement, cost, and each stat set's per-level stat values (numbers).
    sks: every skill the gem grants (crossbow ammo gems keep their damage in the second one)."""
    sets = [ss for sk in sks for ss in sk.get("stat_sets") or []]
    top = {}
    for sk in sks:
        for lv, d in (sk.get("per_level") or {}).items():
            for k, v in d.items():
                top.setdefault(lv, {}).setdefault(k, v)
    levels = sorted({int(l) for ss in sets for l in (ss.get("per_level") or {})} | {int(l) for l in top}, key=int)
    rows = []
    used = {}
    labels = []
    for ss in sets:
        lab = set_label(ss)
        used[lab] = used.get(lab, 0) + 1
        labels.append(lab if used[lab] == 1 else f"{lab} ({used[lab]})")
    for lv in levels:
        row = {"gem": rec["name"], "gem_id": rec["id"], "level": lv, "level_req": req_table.get(str(lv))}
        t = top.get(str(lv)) or {}
        for k in ("costs", "cooldown", "reservations", "stored_uses", "cost_multiplier"):
            if t.get(k) not in (None, {}, []):
                row[k] = t[k]
        out_sets = {}
        for lab, ss in zip(labels, sets):
            pl = (ss.get("per_level") or {}).get(str(lv)) or {}
            static = (ss.get("static") or {}).get("stats") or []
            vals = {}
            for i, v in enumerate(pl.get("stats") or []):
                if v and v.get("value") is not None and i < len(static) and "id" in static[i]:
                    vals[static[i]["id"]] = v["value"]
            entry = {}
            if vals: entry["stats"] = vals
            if pl.get("damage_multiplier") is not None: entry["attack_damage_pct"] = pl["damage_multiplier"]
            if pl.get("crit_chance") is not None: entry["crit_chance"] = pl["crit_chance"] / 100
            if entry: out_sets[lab] = entry
        if out_sets: row["stat_sets"] = out_sets
        rows.append(row)
    return rows


def level_summary(sk):
    out = {}
    for ss in sk.get("stat_sets") or []:
        pl = ss.get("per_level") or {}
        lv = sorted(pl, key=int)
        label = ss.get("label")
        if isinstance(label, list):
            label = next((x for x in label if isinstance(x, str)), None)
        label = label or ss.get("id")
        pick = {}
        for want in ("1", "20"):
            if want in pl:
                pick[want] = stat_lines(pl[want]) + stat_lines(ss.get("static"))
        if not pick and lv:
            pick[lv[-1]] = stat_lines(pl[lv[-1]])
        out[label] = pick
    return out


# ---------------------------------------------------------------- items, mods, currency
# 1.0 split "Shield" into TowerShield, CrestShield and Targe (all still Shields in game); "Shield" kept for older data
EQUIP = {"Map", "Body Armour", "Helmet", "Gloves", "Boots", "Shield", "TowerShield", "CrestShield", "Targe", "Buckler", "Focus", "One Hand Mace", "Two Hand Mace",
         "Warstaff", "Spear", "Bow", "Crossbow", "Talisman", "Ring", "Amulet", "Belt", "One Hand Sword",
         "Two Hand Sword", "Dagger", "One Hand Axe", "Two Hand Axe", "Flail", "Staff", "Wand", "Sceptre", "Claw",
         "TrapTool", "Quiver", "Jewel", "LifeFlask", "ManaFlask", "UtilityFlask", "Charm"}
CURRENCYISH = {"StackableCurrency", "Omen", "SoulCore", "DelveSocketableCurrency", "DelveStackableSocketableCurrency",
               "UncutSkillGemStackable", "UncutReservationGemStackable", "UncutSupportGemStackable", "MapFragment",
               "Breachstone", "PinnacleKeyStackable", "VaultKey", "UltimatumKey", "TowerAugmentation", "Relic",
               "IncubatorStackable", "AtlasCurrency"}


def props(p):
    keep = {}
    for k, v in (p or {}).items():
        if v in (None, "", [], {}):
            continue
        keep[k] = clean(v) if isinstance(v, str) else v
    return keep


def market_names():
    names = set()
    for f in (DATA / "market").glob("ninja-*.jsonl"):
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.strip():
                n = json.loads(line).get("name")
                if n: names.add(n)
    return names


def build_items(mods):
    bases = load("repoe/base_items.json")
    traded = market_names()
    eq, cur = [], []
    for bid, b in bases.items():
        if b["release_state"] not in ("released", "unique_only"):
            continue
        rec = {"id": bid.split("/")[-1], "path": bid, "name": b["name"], "item_class": b["item_class"],
               "drop_level": b["drop_level"], "tags": b["tags"], "release_state": b["release_state"]}
        if b["item_class"] in EQUIP:
            rec.update({"requirements": b.get("requirements"), "properties": props(b["properties"]),
                        "implicits": [mods[m]["text"] if m in mods else m for m in b.get("implicits", [])],
                        "size": [b["inventory_width"], b["inventory_height"]]})
            eq.append(rec)
        elif b["item_class"] in CURRENCYISH:
            p = b["properties"] or {}
            rec.update({"description": clean(p.get("description") or ""), "directions": clean(p.get("directions") or ""),
                        "stack_size": p.get("stack_size"), "traded_on_ninja": rec["name"] in traded})
            cur.append(rec)
    limits = {}
    lim_file = ROOT / "sources" / "poe2db" / "currency-mod-levels.txt"
    if lim_file.exists():
        for line in lim_file.read_text(encoding="utf-8").splitlines():
            if line.startswith("#") or "|" not in line:
                continue
            name, lo, hi = (line.split("|") + ["", ""])[:3]
            limits[name.strip()] = {k: int(v) for k, v in (("min_mod_level", lo), ("max_item_level", hi)) if v.strip()}
    for c in cur:
        if c["name"] in limits:
            c.update(limits[c["name"]])  # source: sources/poe2db/currency-mod-levels.txt
    eq.sort(key=lambda r: (r["item_class"], r["drop_level"], r["name"]))
    cur.sort(key=lambda r: (r["item_class"], r["name"]))
    write_jsonl(DATA / "items" / "bases.jsonl", eq)
    write_jsonl(DATA / "items" / "currency.jsonl", cur)
    write_json(DATA / "items" / "item_classes.json", load("repoe/item_classes.json"))
    # augments: runes, soul cores, talismans (socketables)
    aug = load("repoe/augments.json")
    arr = []
    for aid, a in aug.items():
        b = bases.get(aid, {})
        arr.append({"id": aid.split("/")[-1], "name": b.get("name", aid.split("/")[-1]),
                    "item_class": b.get("item_class"),
                    "effects": {slot: [clean(t) for t in v.get("stat_text", [])] for slot, v in a.get("categories", {}).items()}})
    arr.sort(key=lambda r: r["name"])
    write_jsonl(DATA / "items" / "socketables.jsonl", arr)
    return eq, cur


POOL_CLASSES = {"Amulets", "Belts", "Body Armours", "Boots", "Bows", "Bucklers", "Charms", "Claws", "Crossbows",
                "Daggers", "Flails", "Foci", "Gloves", "Helmets", "Jewels", "Life Flasks", "Mana Flasks",
                "One Hand Axes", "One Hand Maces", "One Hand Swords", "Quarterstaves", "Quivers", "Relics",
                "Rings", "Sceptres", "Shields", "Tower Shields", "Crest Shields", "Targes", "Spears", "Staves", "Tablet", "Talismans", "Traps",
                "Two Hand Axes", "Two Hand Maces", "Two Hand Swords", "Wands", "Waystones"}


def build_mods():
    raw = load("repoe/mods.json")
    keep_domains = {"item", "flask", "misc", "desecrated", "crafted", "jewel", "abyss_jewel", "charm"}
    out, texts = [], {}
    # mods an essence puts on an item; some are "unique"-type mods, which are otherwise left out
    essence_mods = {i for v in load("pob/Essence.json").values() for i in (v.get("mods") or {}).values()}
    # waystone, tablet and relic mods live in other domains but are part of a pool file
    pool_mods = {mid for cls, groups in load("repoe/mods_by_base.json").items() if cls in POOL_CLASSES
                 for e in (groups or {}).values() for aff, v in e["mods"].items() if aff in ("prefix", "suffix", "corrupted")
                 for t in v.values() for mid in t}
    for mid, m in raw.items():
        texts[mid] = clean(m.get("text") or "")
        if mid not in essence_mods and mid not in pool_mods:
            if m["domain"] not in keep_domains:
                continue
            if m["generation_type"] == "unique":
                continue  # unique mods are described in uniques.jsonl
        weights = {w["tag"]: w["weight"] for w in m["spawn_weights"]}
        out.append({
            "id": mid, "affix": m["name"], "domain": m["domain"], "type": m["generation_type"],
            "groups": m["groups"], "family_tags": m["implicit_tags"], "required_level": m["required_level"],
            "text": texts[mid], "stats": m["stats"],
            "spawn_tags": sorted(t for t, w in weights.items() if w > 0),
            "blocked_tags": sorted(t for t, w in weights.items() if w == 0 and t != "default"),
            "essence_only": m.get("is_essence_only", False) or mid in essence_mods and m["generation_type"] == "unique",
            "adds_tags": m.get("adds_tags") or [],
        })
    out.sort(key=lambda r: (r["domain"], r["type"], r["groups"][:1], r["required_level"], r["id"]))
    write_jsonl(DATA / "mods" / "mods.jsonl", out)
    # pools per item class, keyed by tag set
    mbb = load("repoe/mods_by_base.json")
    bases = load("repoe/base_items.json")
    pool_dir = DATA / "mods" / "pools"
    written = set()
    for cls, groups in mbb.items():
        if not groups or cls not in POOL_CLASSES:
            continue
        pool = {}
        for tagset, e in groups.items():
            names = sorted({bases[b]["name"] for b in e["bases"] if b in bases and bases[b]["release_state"] == "released"})
            if not names:
                continue
            pool[tagset] = {"bases": names,
                            "mods": {aff: {grp: dict(sorted(t.items(), key=lambda kv: kv[1])) for grp, t in sorted(v.items())}
                                     for aff, v in e["mods"].items() if aff in ("prefix", "suffix", "corrupted")}}
        if pool:
            f = pool_dir / (re.sub(r"[^A-Za-z0-9]+", "_", cls).strip("_") + ".json")
            write_json(f, pool)
            written.add(f.name)
    for f in pool_dir.glob("*.json"):  # item classes the game no longer has (e.g. Shields, split in 1.0)
        if f.name not in written:
            f.unlink()
    return {m: {"text": t} for m, t in texts.items()}


# ---------------------------------------------------------------- uniques
def parse_pob_unique(txt, slot):
    lines = [l for l in txt.split("\n") if l.strip()]
    name = lines[0]
    variants, meta, mods = [], {}, []
    implicits = 0
    base_opts, base_done = [], False  # the base line can follow Variant lines and can differ per variant
    for l in lines[1:]:
        m = re.match(r"^(Variant|Implicits|Requires Level|League|Source|Selected Variant|Selected Alt Variant|Has Alt Variant|LevelReq|Radius|Limited to|Sockets|Upgrade|Corrupted|Version)\s*:\s*(.*)$", l) \
            or re.match(r"^(Requires Level) (\d+.*)$", l) or re.match(r"^(Corrupted)()$", l)
        if m:
            k, v = m.group(1), m.group(2)
            if k == "Variant": variants.append(v)
            elif k == "Implicits": implicits = int(v)
            else: meta.setdefault(k.lower().replace(" ", "_"), []).append(v)
            continue
        vm = re.match(r"^((?:\{[^}]*\})*)(.*)$", l)
        braces, text = vm.group(1), vm.group(2)
        var = re.search(r"\{variant:([0-9,]+)\}", braces)
        if not base_done:
            vs = [int(x) for x in var.group(1).split(",")] if var else None
            taken = {x for _, v in base_opts for x in v}
            if vs and not taken & set(vs):  # one base line per variant
                base_opts.append((text, vs)); continue
            base_done = True
            if not base_opts:
                base_opts.append((text, None)); continue
        tags = re.search(r"\{tags:([^}]*)\}", braces)
        mods.append({"text": clean(text), "variants": [int(x) for x in var.group(1).split(",")] if var else None,
                     "tags": tags.group(1).split(",") if tags else []})
    cur = len(variants) if variants else None
    if not base_opts:
        raise ValueError(f"{name}: no base line")  # e.g. Special/WatchersEye mod lists, not uniques
    base = next((t for t, v in base_opts if v is None or cur is None or cur in v), base_opts[-1][0])
    def in_cur(m):
        return m["variants"] is None or cur is None or cur in m["variants"]
    current = [m for m in mods if in_cur(m)]
    return {
        "name": name, "base": base, "slot": slot, "variants": variants,
        "implicits": [m["text"] for m in current[:implicits]],
        "explicits": [m["text"] for m in current[implicits:]],
        "tags": sorted({t for m in current for t in m["tags"]} | set(derive_tags(" ".join(m["text"] for m in current)))),
        "meta": meta,
        "older_variant_lines": [{"text": m["text"], "variants": [variants[i - 1] for i in m["variants"] if 0 < i <= len(variants)]}
                                for m in mods if not in_cur(m)],
    }


LOCAL_SLOTS = {"axe", "bow", "claw", "crossbow", "dagger", "flail", "mace", "sceptre", "spear", "staff", "sword",
               "talisman", "wand", "traptool", "body", "boots", "gloves", "helmet", "shield", "focus", "one hand sword",
               "two hand sword", "quarterstaff", "one hand axe", "two hand axe", "one hand mace", "two hand mace",
               "fishing"}


def build_uniques():
    out = []
    base_class = {b["name"]: b["item_class"] for b in load("repoe/base_items.json").values()
                  if b.get("release_state") != "unreleased"}
    udir = RAW / "pob" / "Uniques"
    for f in sorted(udir.glob("*.json")):
        for txt in json.loads(f.read_text(encoding="utf-8")):
            try:
                out.append(parse_pob_unique(txt, f.stem))
            except Exception as e:  # noqa: BLE001
                print("unique parse fail", f.stem, e)
    # pob-generated/: uniques PoB builds at runtime (scripts/pob_generated.py), e.g. Megalomaniac
    for f in sorted((udir / "Special").glob("*.json")) + sorted((RAW / "pob-generated").glob("*.json")):
        for txt in json.loads(f.read_text(encoding="utf-8")) or []:
            try:
                u = parse_pob_unique(txt, "special:" + f.stem)
                cls = base_class.get(u.get("base"))
                if cls:  # slot from the base item, as for the regular files
                    u["slot"] = {"Body Armour": "body"}.get(cls, cls.lower())
                out.append(u)
            except Exception:  # noqa: BLE001
                pass
    known = {u["name"] for u in load("repoe/uniques.json").values()}
    acq = {}
    acq_file = ROOT / "sources" / "wiki" / "unique-acquisition.txt"
    if acq_file.exists():
        for line in acq_file.read_text(encoding="utf-8").splitlines():
            if line.startswith("#") or "|" not in line:
                continue
            name, enabled, restricted, text = (line.split("|", 3) + [""])[:4]
            acq[name] = {"drop_enabled": enabled == "1", "drop_restricted": restricted == "1", "how": text.strip()}
    for u in out:
        u["in_game_data"] = u["name"] in known
        a = acq.get(u["name"])
        if a is None:
            u["acquisition"] = {"drop_enabled": True, "drop_restricted": False,
                                "how": "World drop: any area at or above the base's drop level. Also obtainable with Orb of Chance on the matching base type.",
                                "source": "default (not in wiki restricted list)"}
        else:
            if not a["how"]:
                a["how"] = ("Restricted drop; source not documented on the wiki yet." if a["drop_enabled"]
                            else "Currently not obtainable (drop disabled / legacy).")
            a["source"] = "poe2wiki cargo items table"
            u["acquisition"] = a
    out.sort(key=lambda r: r["name"])
    # Uniques the wiki has but PoB does not (1.0 additions, renames, tablets, relics): name-only stubs.
    stub_file = ROOT / "sources" / "wiki" / "uniques-not-in-pob.txt"
    have = {u["name"] for u in out}
    if stub_file.exists():
        for line in stub_file.read_text(encoding="utf-8").splitlines():
            if line.startswith("#") or "|" not in line:
                continue
            name, icls, base, enabled, restricted, note = (line.split("|", 5) + [""])[:6]
            if name in have:
                continue
            out.append({"name": name, "base": base, "slot": {"Body Armour": "body"}.get(icls, icls.lower()),
                        "variants": [], "implicits": [], "explicits": [], "tags": [], "mods_known": False,
                        "stub_note": note, "in_game_data": False,
                        "acquisition": {"drop_enabled": enabled == "1", "drop_restricted": restricted == "1",
                                        "how": acq.get(name, {}).get("how") or "See the poe2wiki page.",
                                        "source": "poe2wiki cargo items table (2026-12-10)"}})
    out.sort(key=lambda u: u["name"])
    # Patch notes newer than the data: mark uniques that are new, reworked or rebalanced there.
    changes = {}
    for pn in sorted((ROOT / "sources" / "patch-notes").glob("*.md")):
        lines = pn.read_text(encoding="utf-8").splitlines()
        for i, line in enumerate(lines, 1):
            m = re.match(r"- (?:\(NEW\) )?(New|Reworked|Rebalanced) Unique item: (.+?)(?:\.\s*\(previously (.+?)\))?\.?\s*$", line)
            if m:
                c = {"change": m.group(1).lower(), "line": i}
                if m.group(3):
                    c["previously"] = m.group(3).strip()
                cur = changes.setdefault(pn.stem, {}).setdefault(m.group(2).strip(), c)
                cur.update({k: v for k, v in c.items() if k == "previously"})
    renames = {}
    for pn in sorted((ROOT / "sources" / "patch-notes").glob("*.md")):
        last = None
        for line in pn.read_text(encoding="utf-8").splitlines():
            m = re.match(r"- (?:\(NEW\) )?(?:New|Reworked|Rebalanced) Unique item: (.+?)\.?\s*$", line)
            if m:
                last = m.group(1); continue
            m = re.match(r"- (?:(.+?): )?Has been renamed to (.+?)[,.]", line)
            if m and (m.group(1) or last) and (m.group(1) or last) != m.group(2):
                renames[(m.group(1) or last).strip()] = {"patch": pn.stem, "new_name": m.group(2).strip()}
            elif line.strip():
                last = last if line.startswith("- ") else None

    def norm(n):  # patch notes spell some names differently ("Blue Flame Bracers", "Icefang's Orbit")
        n = n.lower().replace("'s ", " ").replace("'", "").replace(" ", "")
        return n[3:] if n.startswith("the") else n
    by_norm = {norm(u["name"]): u for u in out}
    names = set()
    for patch, ch in changes.items():
        for n, c in ch.items():
            u = by_norm.get(norm(n))
            if u:
                names.add(n)
                u.setdefault("patch_changes", {})[patch] = {**c, **({"patch_name": n} if n != u["name"] else {})}
        write_json(ROOT / "indexes" / f"uniques-changes-{patch}.json", {
            "source": f"sources/patch-notes/{patch}.md (line = where the change is described)",
            "new_not_in_data": {n: c for n, c in sorted(ch.items()) if n not in names},
            "in_data_but_changed": {n: c for n, c in sorted(ch.items()) if n in names},
        })
    base_ids = {}
    for bid, b in load("repoe/base_items.json").items():
        if b.get("release_state") in ("released", "unique_only"):
            base_ids.setdefault(b["name"], bid.split("/")[-1])
    for u in out:
        if u["name"] in renames:
            u["renamed"] = renames[u["name"]]
        u["base_id"] = base_ids.get(u["base"])  # null: base not in the game data (see check.py link report)
        ctx = "local" if u["slot"] in LOCAL_SLOTS else "global"  # weapon/armour stats are local to the item
        u["implicit_stats"] = stat_values(u["implicits"], ctx)
        u["explicit_stats"] = stat_values(u["explicits"], ctx)
        unread = pob_unread(u["implicits"] + u["explicits"])
        if unread:
            u["pob_unread"] = unread  # lines PoB's math ignores (index into implicits + explicits)
    write_jsonl(DATA / "uniques" / "uniques.jsonl", out)
    return out


# ---------------------------------------------------------------- misc
def build_misc():
    kw = load("repoe/keywords.json")
    out = [{"id": k, "term": clean(v["term"]), "definition": clean(v["definition"])} for k, v in kw.items() if v.get("term")]
    out.sort(key=lambda r: r["term"].lower())
    write_jsonl(DATA / "keywords.jsonl", out)
    ess = load("pob/Essence.json")
    e_out = [{"id": k.split("/")[-1], "name": v["name"], "tier": v.get("tierLevel"), "type": v.get("type"),
              "mods_by_slot": v.get("mods") or {}} for k, v in ess.items()]
    e_out.sort(key=lambda r: r["name"])
    write_jsonl(DATA / "items" / "essences.jsonl", e_out)


def pob_lines():
    """Path of Building's reading of each stat line (scripts/pob_modparse.py), or {} when it has not been run."""
    p = RAW / "pob-generated" / "modparse.jsonl"
    return {r["line"]: r for r in read_jsonl(p)} if p.exists() else {}


def pob_evidence(stat_ids_per_line, lines, parsed, out):
    """Pair a line's stat ids with PoB's mods for that line: one id gets all mods; n ids pair with n mods."""
    for i, line in enumerate(lines):
        p = parsed.get(line)
        if not p or not p["mods"] or p.get("extra"):
            continue
        ids = list(dict.fromkeys(stat_ids_per_line.get(i, [])))
        if len(ids) == 1:
            out[ids[0]].append(p["mods"])
        elif len(ids) == len(p["mods"]):
            for sid, m in zip(ids, p["mods"]):
                out[sid].append([m])


def by_line(stat_values):
    d = defaultdict(list)
    for sv in stat_values:
        d[sv["line"]].append(sv["id"])
    return d


def build_stats(nodes, actives, supports, uniques):
    """Every game stat id the data uses: where it appears, and how it scales. The class comes from Path of
    Building's own reading of the stat when available (class_source "pob"), else from the stat id's words."""
    used = defaultdict(lambda: defaultdict(int))
    parsed = pob_lines()
    evidence = defaultdict(list)
    mods = read_jsonl(DATA / "mods" / "mods.jsonl")
    for m in mods:
        for st in m["stats"]:
            used[st["id"]]["mods"] += 1
        text = (m["text"] or "").split("\n")
        if len(text) == 1:
            pob_evidence({0: [st["id"] for st in m["stats"]]}, text, parsed, evidence)
    for n in nodes:
        for st in n.get("stat_values", []):
            used[st["id"]]["nodes"] += 1
        pob_evidence(by_line(n.get("stat_values", [])), n["stats"], parsed, evidence)
    for u in uniques:
        for st in u.get("implicit_stats", []) + u.get("explicit_stats", []):
            used[st["id"]]["uniques"] += 1
        pob_evidence(by_line(u.get("implicit_stats", [])), u["implicits"], parsed, evidence)
        pob_evidence(by_line(u.get("explicit_stats", [])), u["explicits"], parsed, evidence)
    for sgem in supports:
        for st in sgem.get("effect_stats", []):
            used[st["id"]]["supports"] += 1
    for r in read_jsonl(DATA / "skills" / "gem_levels.jsonl"):
        if r["level"] != 1:
            continue
        for ss in (r.get("stat_sets") or {}).values():
            for sid in ss.get("stats", {}):
                used[sid]["gems"] += 1
    for a in actives:
        for ss in a.get("stat_sets", []):
            for sid in ss.get("constant_stats", {}):
                used[sid]["gems"] += 1
    # gem and support stats: PoB's stat maps (global map first, then the skill's own map)
    smap = RAW / "pob-generated" / "stat_map.jsonl"
    gem_map = defaultdict(list)
    if smap.exists():
        for r in read_jsonl(smap):
            gem_map[r["stat"]].insert(0 if r.get("skill") is None else len(gem_map[r["stat"]]), r["mods"])
    if _TRANS is None:
        stat_values([])
    out = []
    for sid in sorted(used):
        rec = {"id": sid, **classify(sid), "conditions": [], "class_source": "stat_id_words"}
        cands = [c for c in (classify_pob(m) for m in gem_map.get(sid, [])[:1] + evidence.get(sid, [])) if c]
        if cands:
            votes = defaultdict(int)
            for c in cands:
                votes[json.dumps(c, sort_keys=True)] += 1
            best = json.loads(max(votes, key=votes.get))
            if best["kind"] != "other" or rec["kind"] == "other":
                rec.update(best)
                rec["class_source"] = "pob"
        rec.update({"text": _TRANS.templates.get(sid), "used_by": dict(sorted(used[sid].items()))})
        out.append(rec)
    write_jsonl(DATA / "stats.jsonl", out)
    return out


def main():
    nodes = build_tree()
    acts, sups = build_skills()
    mods = build_mods()
    eq, cur = build_items({k: v for k, v in mods.items()})
    uniq = build_uniques()
    build_misc()
    stats = build_stats(nodes, acts, sups, uniq)
    write_json(DATA / "BUILD_INFO.json", {
        "label": LABEL, "counts": {"tree_nodes": len(nodes), "active_gems": len(acts), "support_gems": len(sups),
                                   "equipment_bases": len(eq), "currency_like": len(cur), "uniques": len(uniq),
                                   "stats": len(stats)}})
    print("built", LABEL)


if __name__ == "__main__":
    main()
