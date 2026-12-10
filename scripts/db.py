#!/usr/bin/env python3
"""SQLite database built from data/ (the JSONL files stay the source of truth; never edit the database).

  python3 -I scripts/db.py build                 # (re)build db/poe2.sqlite (a few seconds; gitignored)
  python3 -I scripts/db.py sql "<SELECT ...>"    # run a query (rebuilds first when data/ is newer)
  python3 -I scripts/db.py tables                # tables, views and their columns
  python3 -I scripts/db.py links                 # broken links between tables + coverage per table
  python3 -I scripts/db.py scales "<Skill>"      # stats that can scale a skill, by layer (derived, rough)

Layout and example queries: docs/data-model.md. Derived columns (stats.kind/scopes, *_tags from keyword match)
are search aids; Path of Building (scripts/pob.py) gives exact numbers.
"""
import json, os, sqlite3, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from common import read_jsonl  # noqa: E402
from odds import coe_base  # noqa: E402

DATA = ROOT / "data"
DB = ROOT / "db" / "poe2.sqlite"

SCHEMA = """
CREATE TABLE gems (id TEXT PRIMARY KEY, name TEXT NOT NULL, gem_type TEXT, color TEXT, tier INT, max_level INT,
  family TEXT, req_str_weight INT, req_dex_weight INT, req_int_weight INT, cast_time_ms INT, description TEXT,
  support_text TEXT, lineage INT, cost_multiplier INT, weapon_restrictions TEXT);
CREATE TABLE gem_tags (gem_id TEXT REFERENCES gems, tag TEXT);              -- display tags (Spell, AoE, Fire)
CREATE TABLE gem_skill_types (gem_id TEXT REFERENCES gems, skill_type TEXT, minion INT); -- engine types (support rules)
CREATE TABLE gem_levels (gem_id TEXT REFERENCES gems, level INT, level_req INT, mana_cost REAL, life_cost REAL,
  spirit_reservation REAL, cooldown REAL, stored_uses INT, costs_json TEXT, PRIMARY KEY (gem_id, level));
CREATE TABLE gem_sets (gem_id TEXT REFERENCES gems, stat_set TEXT, crit_chance REAL, attack_damage_pct REAL);
CREATE TABLE gem_stats (gem_id TEXT REFERENCES gems, stat_set TEXT, level INT, stat_id TEXT REFERENCES stats,
  value REAL);                                                              -- level NULL = same at every level
CREATE TABLE gem_granted_skills (gem_id TEXT REFERENCES gems, ord INT, skill_id TEXT);
CREATE TABLE support_rules (support_id TEXT REFERENCES gems, rule TEXT, expr_json TEXT); -- allowed/excluded/added
CREATE TABLE support_compat (active_id TEXT REFERENCES gems, support_id TEXT REFERENCES gems);
CREATE TABLE support_stats (support_id TEXT REFERENCES gems, stat_id TEXT REFERENCES stats, value REAL);

CREATE TABLE mods (id TEXT PRIMARY KEY, affix TEXT, domain TEXT, gen_type TEXT, mod_group TEXT,
  required_level INT, text TEXT, essence_only INT);
CREATE TABLE mod_stats (mod_id TEXT REFERENCES mods, stat_id TEXT REFERENCES stats, min REAL, max REAL);
CREATE TABLE mod_tags (mod_id TEXT REFERENCES mods, tag TEXT);              -- in-game mod tags (fire, damage, ...)
CREATE TABLE mod_spawn_tags (mod_id TEXT REFERENCES mods, tag TEXT, allowed INT);
CREATE TABLE mod_weights (mod_id TEXT REFERENCES mods, coe_base TEXT, weight REAL); -- Craft of Exile ESTIMATES
CREATE TABLE pool (base_id TEXT,  -- bases.id, or currency.id for waystones, tablets and relics
  mod_id TEXT REFERENCES mods, affix TEXT, mod_group TEXT,
  min_ilvl INT, tier INT);  -- exact: which mods roll on which base; tier 1 = highest level in its group there

CREATE TABLE bases (id TEXT PRIMARY KEY, name TEXT, item_class TEXT, drop_level INT, req_level INT, req_str INT,
  req_dex INT, req_int INT, armour INT, evasion INT, energy_shield INT, block INT, phys_min INT, phys_max INT,
  crit_chance REAL, attack_time_ms INT, weapon_range INT, movement_speed INT, width INT, height INT,
  release_state TEXT, coe_base TEXT);
CREATE TABLE base_tags (base_id TEXT REFERENCES bases, tag TEXT);
CREATE TABLE base_implicits (base_id TEXT REFERENCES bases, line INT, text TEXT);
CREATE TABLE currency (id TEXT PRIMARY KEY, name TEXT, item_class TEXT, drop_level INT, description TEXT,
  directions TEXT, stack_size INT, traded_on_ninja INT, min_mod_level INT, max_item_level INT);
CREATE TABLE essences (id TEXT PRIMARY KEY, name TEXT, tier INT, type TEXT);
CREATE TABLE essence_mods (essence_id TEXT REFERENCES essences, slot TEXT, mod_id TEXT REFERENCES mods);
CREATE TABLE socketables (id TEXT PRIMARY KEY, name TEXT, item_class TEXT);
CREATE TABLE socketable_effects (socketable_id TEXT REFERENCES socketables, slot TEXT, text TEXT);

CREATE TABLE uniques (id INTEGER PRIMARY KEY, name TEXT, base TEXT, base_id TEXT REFERENCES bases, slot TEXT,
  requires_level INT, in_game_data INT, mods_known INT, drop_enabled INT, drop_restricted INT, how_to_get TEXT,
  changed_in_1_0 TEXT);
CREATE TABLE unique_lines (unique_id INT REFERENCES uniques, part TEXT, line INT, text TEXT, pob_reads INT);
  -- pob_reads 0: Path of Building's math ignores this line (all or part of it)
CREATE TABLE unique_stats (unique_id INT REFERENCES uniques, part TEXT, line INT, stat_id TEXT REFERENCES stats,
  min REAL, max REAL, span INT);  -- span 2: the stat's text continues on the next line
CREATE TABLE unique_tags (unique_id INT REFERENCES uniques, tag TEXT);      -- keyword-derived

CREATE TABLE nodes (id TEXT PRIMARY KEY, name TEXT, kind TEXT, ascendancy TEXT, x INT, y INT, anoint_only INT,
  grants_skill TEXT);
CREATE TABLE node_lines (node_id TEXT REFERENCES nodes, line INT, text TEXT, pob_reads INT);
CREATE TABLE node_stats (node_id TEXT REFERENCES nodes, line INT, stat_id TEXT REFERENCES stats, min REAL,
  max REAL);
CREATE TABLE node_links (a TEXT REFERENCES nodes, b TEXT REFERENCES nodes);
CREATE TABLE node_tags (node_id TEXT REFERENCES nodes, tag TEXT);          -- keyword-derived
CREATE TABLE classes (name TEXT PRIMARY KEY, start_node TEXT REFERENCES nodes, base_str INT, base_dex INT,
  base_int INT);
CREATE TABLE ascendancies (id TEXT PRIMARY KEY, name TEXT, class TEXT REFERENCES classes,
  start_node TEXT REFERENCES nodes);

CREATE TABLE stats (id TEXT PRIMARY KEY, kind TEXT, text TEXT, used_by_json TEXT, conditions TEXT,
  class_source TEXT, pob_mods_json TEXT);  -- kind: from PoB's reading (class_source 'pob') or the id's words
CREATE TABLE stat_damage_types (stat_id TEXT REFERENCES stats, damage_type TEXT);
CREATE TABLE stat_scopes (stat_id TEXT REFERENCES stats, scope TEXT);

CREATE TABLE prices (league TEXT, category TEXT, slug TEXT, name TEXT, base TEXT, corrupted INT,
  divine_value REAL, volume_divine REAL, listing_count INT, change_7d_pct REAL, snapshot TEXT);
CREATE TABLE keywords (id TEXT PRIMARY KEY, term TEXT, definition TEXT);

-- every place a stat comes from, in one shape
CREATE VIEW stat_sources AS
  SELECT 'mod' AS source, m.id AS source_id, m.text AS name, ms.stat_id, ms.min, ms.max
    FROM mod_stats ms JOIN mods m ON m.id = ms.mod_id
  UNION ALL SELECT 'node', n.id, n.name, ns.stat_id, ns.min, ns.max
    FROM node_stats ns JOIN nodes n ON n.id = ns.node_id
  UNION ALL SELECT 'unique', u.name, u.name, us.stat_id, us.min, us.max
    FROM unique_stats us JOIN uniques u ON u.id = us.unique_id
  UNION ALL SELECT 'support', g.id, g.name, ss.stat_id, ss.value, ss.value
    FROM support_stats ss JOIN gems g ON g.id = ss.support_id;
-- what can roll on a base, with the item level it needs and the estimated weight
CREATE VIEW pool_weights AS
  SELECT b.name AS base, b.item_class, p.affix, p.mod_group, p.tier, p.mod_id, p.min_ilvl, m.text, w.weight
    FROM pool p JOIN bases b ON b.id = p.base_id JOIN mods m ON m.id = p.mod_id
    LEFT JOIN mod_weights w ON w.mod_id = p.mod_id AND w.coe_base = b.coe_base;
-- a gem's numbers at every level (damage, costs)
CREATE VIEW gem_level_stats AS
  SELECT g.name AS gem, s.stat_set, s.level, l.level_req, l.mana_cost, s.stat_id, s.value
    FROM gem_stats s JOIN gems g ON g.id = s.gem_id
    LEFT JOIN gem_levels l ON l.gem_id = s.gem_id AND l.level = s.level;

CREATE INDEX i_gem_name ON gems(name);
CREATE INDEX i_gem_stats ON gem_stats(gem_id, level);
CREATE INDEX i_gem_stats_stat ON gem_stats(stat_id);
CREATE INDEX i_mod_stats ON mod_stats(stat_id);
CREATE INDEX i_mod_stats_mod ON mod_stats(mod_id);
CREATE INDEX i_pool_base ON pool(base_id);
CREATE INDEX i_pool_mod ON pool(mod_id);
CREATE INDEX i_weights ON mod_weights(mod_id, coe_base);
CREATE INDEX i_node_stats ON node_stats(stat_id);
CREATE INDEX i_unique_stats ON unique_stats(stat_id);
CREATE INDEX i_node_links ON node_links(a);
CREATE INDEX i_base_name ON bases(name);
"""


def jl(rel):
    return read_jsonl(DATA / rel)


def num(v):
    return v if isinstance(v, (int, float)) else None


def load(con):
    ins = lambda t, rows: con.executemany(  # noqa: E731
        f"INSERT INTO {t} VALUES ({','.join('?' * len(rows[0]))})", rows) if rows else None
    # ---- stats first: everything else points at them
    stats = jl("stats.jsonl")
    ins("stats", [(s["id"], s["kind"], s.get("text"), json.dumps(s["used_by"]), ",".join(s.get("conditions") or []) or None,
                   s.get("class_source"), json.dumps(s["pob_mods"]) if s.get("pob_mods") else None) for s in stats])
    ins("stat_damage_types", [(s["id"], d) for s in stats for d in s["damage_types"]])
    ins("stat_scopes", [(s["id"], sc) for s in stats for sc in s["scopes"]])
    # ---- gems
    acts, sups = jl("skills/actives.jsonl"), jl("skills/supports.jsonl")
    gid = {}
    rows, tags, types = [], [], []
    for g in acts + sups:
        gid[g["name"]] = g["id"]
        rw = g.get("requirement_weights") or {}
        rows.append((g["id"], g["name"], g["gem_type"], g.get("color"), g.get("tier"), g.get("max_level"),
                     g.get("family"), rw.get("strength"), rw.get("dexterity"), rw.get("intelligence"),
                     g.get("cast_time_ms"), g.get("description"), g.get("support_text"), int(bool(g.get("lineage"))),
                     g.get("cost_multiplier"), ",".join(g.get("weapon_restrictions") or []) or None))
        tags += [(g["id"], t) for t in g["gem_tags"]]
        types += [(g["id"], t, 0) for t in g.get("skill_types") or []]
        types += [(g["id"], t, 1) for t in g.get("minion_types") or []]
    ins("gems", rows); ins("gem_tags", tags); ins("gem_skill_types", types)
    ins("gem_granted_skills", [(g["id"], i, sk) for g in acts + sups for i, sk in enumerate(g.get("granted_skills") or [])])
    ins("support_rules", [(g["id"], rule, json.dumps(g.get(rule + "_types"))) for g in sups
                          for rule in ("allowed", "excluded", "added") if g.get(rule + "_types")])
    lv_rows, st_rows, set_rows = [], [], []
    for r in jl("skills/gem_levels.jsonl"):
        c = r.get("costs") or {}
        res = r.get("reservations") or {}
        lv_rows.append((r["gem_id"], r["level"], r.get("level_req"), num(c.get("Mana")), num(c.get("Life")),
                        num(res.get("spirit") if isinstance(res, dict) else None), num(r.get("cooldown")),
                        r.get("stored_uses"), json.dumps(c) if c else None))
        for sset, e in (r.get("stat_sets") or {}).items():
            for sid, v in (e.get("stats") or {}).items():
                st_rows.append((r["gem_id"], sset, r["level"], sid, v))
            if "attack_damage_pct" in e:
                st_rows.append((r["gem_id"], sset, r["level"], "_attack_damage_pct", e["attack_damage_pct"]))
    for a in acts:
        for ss in a.get("stat_sets") or []:
            set_rows.append((a["id"], ss["label"], ss.get("crit_chance"), ss.get("attack_damage_pct")))
            st_rows += [(a["id"], ss["label"], None, sid, v) for sid, v in ss["constant_stats"].items()
                        if isinstance(v, (int, float))]
    ins("gem_levels", lv_rows); ins("gem_stats", st_rows); ins("gem_sets", set_rows)
    compat = json.loads((ROOT / "indexes" / "support-compat.json").read_text(encoding="utf-8"))
    ins("support_compat", [(gid.get(a, a), gid.get(s, s)) for a, ss in compat.items() for s in ss])
    ins("support_stats", [(s["id"], e["id"], e["value"]) for s in sups for e in s.get("effect_stats") or []
                          if isinstance(e["value"], (int, float))])
    # ---- mods
    mods = jl("mods/mods.jsonl")
    ins("mods", [(m["id"], m["affix"], m["domain"], m["type"], (m["groups"] or [None])[0], m["required_level"],
                  m["text"], int(bool(m["essence_only"]))) for m in mods])
    ins("mod_stats", [(m["id"], s["id"], s.get("min"), s.get("max")) for m in mods for s in m["stats"]])
    ins("mod_tags", [(m["id"], t) for m in mods for t in m["family_tags"]])
    ins("mod_spawn_tags", [(m["id"], t, 1) for m in mods for t in m["spawn_tags"]] +
        [(m["id"], t, 0) for m in mods for t in m["blocked_tags"]])
    ins("mod_weights", [(w["mod_id"], w["coe_base"], w["weight"]) for w in jl("mods/weights-coe.jsonl")])
    # ---- bases
    bases = jl("items/bases.jsonl")
    bid = {}
    rows = []
    for b in bases:
        bid.setdefault(b["name"], b["id"])
        p, rq = b.get("properties") or {}, b.get("requirements") or {}
        g = lambda k: (p.get(k) or {}).get("max") if isinstance(p.get(k), dict) else p.get(k)  # noqa: E731
        rows.append((b["id"], b["name"], b["item_class"], b["drop_level"], rq.get("level"), rq.get("strength"),
                     rq.get("dexterity"), rq.get("intelligence"), g("armour"), g("evasion"), g("energy_shield"),
                     g("block"), g("physical_damage_min"), g("physical_damage_max"),
                     (g("critical_strike_chance") or 0) / 100 or None, g("attack_time"), g("range"),
                     g("movement_speed"), (b.get("size") or [None, None])[0], (b.get("size") or [None, None])[1],
                     b["release_state"], coe_base(b)))
    ins("bases", rows)
    ins("base_tags", [(b["id"], t) for b in bases for t in b["tags"]])
    ins("base_implicits", [(b["id"], i, t) for b in bases for i, t in enumerate(b.get("implicits") or [])])
    cur = jl("items/currency.jsonl")
    for c in cur:
        bid.setdefault(c["name"], c["id"])
    pool = []
    for f in sorted((DATA / "mods" / "pools").glob("*.json")):
        for e in json.loads(f.read_text(encoding="utf-8")).values():
            for bname in e["bases"]:
                for aff, groups in e["mods"].items():
                    for grp, tiers in groups.items():
                        ranked = sorted(tiers.items(), key=lambda kv: -kv[1])
                        for t, (mid, lvl) in enumerate(ranked, 1):
                            pool.append((bid.get(bname, bname), mid, aff, grp, lvl, t))
    ins("pool", pool)
    ins("currency", [(c["id"], c["name"], c["item_class"], c["drop_level"], c.get("description"),
                      c.get("directions"), c.get("stack_size"), int(bool(c.get("traded_on_ninja"))),
                      c.get("min_mod_level"), c.get("max_item_level")) for c in cur])
    ess = jl("items/essences.jsonl")
    ins("essences", [(e["id"], e["name"], e.get("tier"), e.get("type")) for e in ess])
    ins("essence_mods", [(e["id"], s, m) for e in ess for s, m in (e.get("mods_by_slot") or {}).items()])
    soc = jl("items/socketables.jsonl")
    ins("socketables", [(s["id"], s["name"], s.get("item_class")) for s in soc])
    ins("socketable_effects", [(s["id"], k, t) for s in soc for k, v in (s.get("effects") or {}).items() for t in v])
    # ---- uniques
    rows, lines, ustats, utags = [], [], [], []
    for i, u in enumerate(jl("uniques/uniques.jsonl"), 1):
        a = u.get("acquisition") or {}
        req = ((u.get("meta") or {}).get("requires_level") or [None])[0]
        req = int(str(req).split()[0]) if req and str(req).split()[0].isdigit() else None
        ch = ",".join(sorted({c["change"] for c in (u.get("patch_changes") or {}).values()})) or None
        rows.append((i, u["name"], u["base"], u.get("base_id"), u["slot"], req, int(bool(u.get("in_game_data"))),
                     int(u.get("mods_known", True)), int(bool(a.get("drop_enabled"))),
                     int(bool(a.get("drop_restricted"))), a.get("how"), ch))
        unread = set(u.get("pob_unread") or [])
        n_imp = len(u.get("implicits") or [])
        for part, off in (("implicit", 0), ("explicit", n_imp)):
            lines += [(i, part, n, t, int(n + off not in unread)) for n, t in enumerate(u.get(part + "s") or [])]
            ustats += [(i, part, s["line"], s["id"], s["min"], s["max"], s.get("span", 1)) for s in u.get(part + "_stats") or []]
        utags += [(i, t) for t in u.get("tags") or []]
    ins("uniques", rows); ins("unique_lines", lines); ins("unique_stats", ustats); ins("unique_tags", utags)
    # ---- tree
    nodes = jl("tree/nodes.jsonl")
    ins("nodes", [(n["id"], n["name"], n["kind"], n.get("ascendancy"), n["xy"][0], n["xy"][1],
                   int(bool(n.get("anoint_only"))), n.get("grants_skill")) for n in nodes])
    ins("node_lines", [(n["id"], i, t, int(i not in (n.get("pob_unread") or []))) for n in nodes
                       for i, t in enumerate(n["stats"])])
    ins("node_stats", [(n["id"], s["line"], s["id"], s["min"], s["max"]) for n in nodes for s in n.get("stat_values") or []])
    ins("node_links", [(n["id"], o) for n in nodes for o in n["links"]])
    ins("node_tags", [(n["id"], t) for n in nodes for t in n["tags"]])
    cls = json.loads((DATA / "tree" / "classes.json").read_text(encoding="utf-8"))
    ins("classes", [(c["name"], c.get("start_node"), c["base_attributes"]["str"], c["base_attributes"]["dex"],
                     c["base_attributes"]["int"]) for c in cls])
    ins("ascendancies", [(a["id"], a["name"], c["name"], a.get("start_node")) for c in cls for a in c["ascendancies"]])
    # ---- prices and glossary
    rows = []
    for f in sorted((DATA / "market").glob("ninja-*.jsonl")):
        meta = f.with_name(f.name[:-len(".jsonl")] + ".meta.json")
        m = json.loads(meta.read_text(encoding="utf-8")) if meta.exists() else {}
        snap = m.get("fetched_utc") or m.get("fetched") or m.get("snapshot")
        for r in read_jsonl(f):
            rows.append((m.get("league") or f.stem, r.get("category"), r.get("id"), r.get("name"), r.get("base"),
                         int(bool(r.get("corrupted"))), r.get("divine_value"), r.get("volume_divine"),
                         r.get("listing_count"), r.get("change_7d_pct"), snap))
    ins("prices", rows)
    ins("keywords", [(k["id"], k["term"], k["definition"]) for k in jl("keywords.jsonl")])


def build(path=DB):
    path = Path(path)
    if str(path) != ":memory:":
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        if tmp.exists():
            tmp.unlink()
        con = sqlite3.connect(tmp)
    else:
        con = sqlite3.connect(":memory:")
    con.executescript(SCHEMA)
    load(con)
    import synergy  # synergy catalogue tables (mechanics, synergy_links, synergy_queue); docs/synergy.md
    synergy.load_db(con)
    con.commit()
    if str(path) != ":memory:":
        con.close()
        os.replace(tmp, path)
        return sqlite3.connect(path)
    return con


def connect():
    """Open the database, rebuilding it when any data/ or indexes/ file is newer."""
    newest = max(p.stat().st_mtime for d in (DATA, ROOT / "indexes") for p in d.rglob("*") if p.is_file())
    newest = max(newest, Path(__file__).stat().st_mtime)
    if not DB.exists() or DB.stat().st_mtime < newest:
        return build()
    return sqlite3.connect(DB)


# ---------------------------------------------------------------- links and coverage
# (description, SQL returning offending rows, severity). "error" = a build bug; "warn" = known source gap.
LINKS = [
    ("gem_levels without a gem", "SELECT gem_id FROM gem_levels WHERE gem_id NOT IN (SELECT id FROM gems)", "error"),
    ("support_compat names not in gems",
     "SELECT active_id || ' / ' || support_id FROM support_compat WHERE active_id NOT IN (SELECT id FROM gems) "
     "OR support_id NOT IN (SELECT id FROM gems)", "error"),
    ("pool rows whose mod is not in mods", "SELECT DISTINCT mod_id FROM pool WHERE mod_id NOT IN (SELECT id FROM mods)", "error"),
    ("pool rows whose base is not in bases or currency",
     "SELECT DISTINCT base_id FROM pool WHERE base_id NOT IN (SELECT id FROM bases UNION SELECT id FROM currency)", "error"),
    ("essence mods not in mods", "SELECT DISTINCT mod_id FROM essence_mods WHERE mod_id NOT IN (SELECT id FROM mods)", "error"),
    ("weights for mods not in mods", "SELECT DISTINCT mod_id FROM mod_weights WHERE mod_id NOT IN (SELECT id FROM mods)", "error"),
    ("stat ids used but not in stats",
     "SELECT DISTINCT stat_id FROM stat_sources WHERE stat_id NOT IN (SELECT id FROM stats)", "error"),
    ("node links to unknown nodes", "SELECT a || '-' || b FROM node_links WHERE b NOT IN (SELECT id FROM nodes)", "error"),
    ("class/ascendancy start nodes missing",
     "SELECT name FROM classes WHERE start_node IS NOT NULL AND start_node NOT IN (SELECT id FROM nodes) "
     "UNION ALL SELECT name FROM ascendancies WHERE start_node IS NOT NULL AND start_node NOT IN (SELECT id FROM nodes)", "error"),
    ("uniques whose base is not in the game data", "SELECT name || ' (' || base || ')' FROM uniques WHERE base_id IS NULL", "warn"),
    ("uniques with no current mods known (name-only stubs)", "SELECT name FROM uniques WHERE mods_known = 0", "warn"),
    ("prices that match no item, gem or unique",
     "SELECT DISTINCT name FROM prices WHERE name NOT IN (SELECT name FROM uniques UNION SELECT name FROM currency "
     "UNION SELECT name FROM gems UNION SELECT name FROM socketables UNION SELECT name FROM bases)", "warn"),
]
COVERAGE = [
    ("tree node lines mapped to stat ids",
     "SELECT COUNT(DISTINCT node_id || ':' || line) FROM node_stats",
     "SELECT COUNT(*) FROM node_lines WHERE text NOT LIKE 'Grants Skill:%' AND text NOT LIKE '%Passive Skill Point%'"),
    ("unique lines mapped to stat ids",
     "SELECT COUNT(*) FROM unique_lines l WHERE text NOT LIKE 'Grants Skill:%' AND EXISTS (SELECT 1 FROM unique_stats s "
     "WHERE s.unique_id = l.unique_id AND s.part = l.part AND (s.line = l.line OR s.line = l.line - 1 AND s.span = 2))",
     "SELECT COUNT(*) FROM unique_lines WHERE text NOT LIKE 'Grants Skill:%'"),
    ("item mods with a Craft of Exile weight (estimate)",
     "SELECT COUNT(*) FROM mods WHERE domain = 'item' AND gen_type IN ('prefix','suffix') AND id IN (SELECT mod_id FROM mod_weights)",
     "SELECT COUNT(*) FROM mods WHERE domain = 'item' AND gen_type IN ('prefix','suffix')"),
    ("pool rows with a weight for their base (estimate)",
     "SELECT COUNT(*) FROM pool_weights WHERE weight IS NOT NULL", "SELECT COUNT(*) FROM pool_weights"),
    ("active gems with per-level numbers",
     "SELECT COUNT(DISTINCT gem_id) FROM gem_stats WHERE level IS NOT NULL AND gem_id IN (SELECT id FROM gems WHERE gem_type != 'support')",
     "SELECT COUNT(*) FROM gems WHERE gem_type != 'support'"),
    ("gem levels with a level requirement",
     "SELECT COUNT(*) FROM gem_levels WHERE level_req IS NOT NULL", "SELECT COUNT(*) FROM gem_levels"),
    ("stats classified by Path of Building's own reading (rest: from the stat id's words)",
     "SELECT COUNT(*) FROM stats WHERE class_source = 'pob'", "SELECT COUNT(*) FROM stats"),
    ("tree node lines Path of Building's math reads",
     "SELECT COUNT(*) FROM node_lines WHERE pob_reads = 1", "SELECT COUNT(*) FROM node_lines"),
    ("unique lines Path of Building's math reads",
     "SELECT COUNT(*) FROM unique_lines WHERE pob_reads = 1", "SELECT COUNT(*) FROM unique_lines"),
    ("uniques with their current mods known", "SELECT COUNT(*) FROM uniques WHERE mods_known = 1",
     "SELECT COUNT(*) FROM uniques"),
    ("restricted-drop uniques with a documented source",
     "SELECT COUNT(*) FROM uniques WHERE drop_restricted = 1 AND how_to_get NOT LIKE '%not documented%' "
     "AND how_to_get NOT LIKE 'See the poe2wiki page%'",
     "SELECT COUNT(*) FROM uniques WHERE drop_restricted = 1"),
]


def link_report(con, limit=8):
    """Return (problems, coverage): problems = [(severity, description, count, examples)]."""
    problems = []
    import synergy
    has_syn = con.execute("SELECT 1 FROM sqlite_master WHERE name = 'synergy_links'").fetchone()
    links, coverage = (LINKS + synergy.LINKS, COVERAGE + synergy.COVERAGE) if has_syn else (LINKS, COVERAGE)
    for desc, sql, sev in links:
        rows = [r[0] for r in con.execute(sql)]
        if rows:
            problems.append((sev, desc, len(rows), rows[:limit]))
    cov = []
    for desc, hit_sql, tot_sql in coverage:
        hit, tot = con.execute(hit_sql).fetchone()[0], con.execute(tot_sql).fetchone()[0]
        cov.append((desc, hit, tot))
    return problems, cov


# ---------------------------------------------------------------- scales
TYPE_SCOPE = {"spell": "spell", "attack": "attack", "melee": "melee", "projectile": "projectile", "area": "area",
              "minion": "minion", "totem": "totem", "trap": "trap", "warcry": "warcry", "aura": "aura",
              "herald": "herald", "channel": "channelling", "slam": "slam", "strike": "strike", "nova": "nova",
              "curse": "curse", "appliescurse": "curse", "remnant": "remnant", "offering": "offering",
              "shapeshift": "shapeshift", "plant": "plant", "grenade": "grenade", "barrage": "barrage",
              "companion": "companion", "storm": "storm", "invocation": "invocation"}
DMG = {"fire", "cold", "lightning", "chaos", "physical"}
AILMENT_OF = {"fire": "ignite", "lightning": "shock", "cold": "freeze", "physical": "bleed", "chaos": "poison"}
LAYERS = ["added", "increased", "more", "extra_as", "conversion", "penetration", "crit_chance", "crit_damage", "speed",
          "gem_level"]
WEAPONS = {"bow", "crossbow", "spear", "mace", "sword", "axe", "dagger", "claw", "flail", "quarterstaff", "wand",
           "sceptre", "unarmed"}


def scales(con, skill):
    g = con.execute("SELECT id, name, weapon_restrictions FROM gems WHERE name = ? COLLATE NOCASE", (skill,)).fetchone()
    if not g:
        sys.exit(f"no gem named {skill!r}")
    words = {r[0].lower() for r in con.execute(
        "SELECT skill_type FROM gem_skill_types WHERE gem_id = ? UNION SELECT tag FROM gem_tags WHERE gem_id = ?",
        (g[0], g[0]))}
    scopes = {v for k, v in TYPE_SCOPE.items() if k in words}
    dmg = {d for d in DMG if d in words}
    base_dmg = {r[0] for r in con.execute(
        "SELECT stat_id FROM gem_stats WHERE gem_id = ? AND stat_id LIKE '%damage%'", (g[0],))}
    for sid in base_dmg:
        dmg |= {d for d in DMG if d in sid}
    if "attack" in scopes:
        dmg |= DMG  # attacks deal whatever the weapon and added damage give them
    if "damage" in words or base_dmg:
        scopes |= {"hit", "ailment", "damage_over_time"}  # hits can inflict damaging ailments
    if "damageovertime" in words or "dot" in words:
        scopes |= {"damage_over_time"}
    scopes |= {AILMENT_OF[d] for d in dmg}
    if "attack" in scopes:
        scopes |= WEAPONS | {"weapon"}  # weapon-specific stats apply when that weapon is used
    print(f"{g[1]}: skill words {sorted(words)}")
    print(f"  damage types {sorted(dmg) or ['(none found)']}, scopes {sorted(scopes)}")
    print("  A stat counts when its damage types overlap the skill's (or it has none) and every scope it needs")
    print("  (Path of Building's Spell/Attack/Projectile/Hit flags, else words in the stat id) is one the skill has.")
    print("  Unconditional stats first. Check real numbers with scripts/pob.py.\n")
    rows = con.execute("SELECT id, kind, text, used_by_json, conditions FROM stats WHERE kind IN (%s)" %
                       ",".join("?" * len(LAYERS)), LAYERS).fetchall()
    dt = {}
    for sid, d in con.execute("SELECT stat_id, damage_type FROM stat_damage_types"):
        dt.setdefault(sid, set()).add(d)
    sc = {}
    for sid, s in con.execute("SELECT stat_id, scope FROM stat_scopes"):
        sc.setdefault(sid, set()).add(s)
    by_layer = {}
    for sid, kind, text, used, conds in rows:
        d, s = dt.get(sid, set()), sc.get(sid, set())
        if d and not d & dmg:
            continue
        if not s <= scopes:
            continue
        u = json.loads(used)
        u.pop("gems", None)
        if not u:
            continue
        key = text or sid
        if key in by_layer.setdefault(kind, {}):  # min/max pairs ("Adds # to #") share one text
            continue
        by_layer[kind][key] = (0 if conds else 1, sum(u.values()), sid, text, u, conds)
    for layer in LAYERS:
        items = sorted(by_layer.get(layer, {}).values(), reverse=True)
        if not items:
            continue
        print(f"[{layer}] {len(items)} stats")
        for _, n, sid, text, u, conds in items[:10]:
            src = ", ".join(f"{k} {v}" for k, v in u.items())
            print(f"  {(text or sid)[:70]:70s} {src}" + (f"  [only if {conds}]" if conds else ""))
        print()


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("build", "sql", "tables", "links", "scales"):
        sys.exit(__doc__)
    cmd = sys.argv[1]
    if cmd == "build":
        con = build()
        n = con.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table'").fetchone()[0]
        print(f"built {DB.relative_to(ROOT)}: {n} tables, {DB.stat().st_size // 1024} KB")
        return
    con = connect()
    if cmd == "sql":
        cur = con.execute(sys.argv[2])
        cols = [d[0] for d in cur.description or []]
        print("\t".join(cols))
        for r in cur:
            print("\t".join("" if v is None else str(v) for v in r))
    elif cmd == "tables":
        for name, typ in con.execute("SELECT name, type FROM sqlite_master WHERE type IN ('table','view') ORDER BY type, name"):
            cols = [r[1] for r in con.execute(f"PRAGMA table_info({name})")]
            n = con.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
            print(f"{typ:5s} {name} ({n} rows): {', '.join(cols)}")
    elif cmd == "links":
        problems, cov = link_report(con)
        for sev, desc, n, ex in problems:
            print(f"{sev.upper():5s} {desc}: {n} (e.g. {'; '.join(map(str, ex))})")
        if not problems:
            print("no broken links")
        print("\ncoverage:")
        for desc, hit, tot in cov:
            print(f"  {100 * hit / tot if tot else 0:5.1f}%  {hit}/{tot}  {desc}")
    elif cmd == "scales":
        scales(con, sys.argv[2])


if __name__ == "__main__":
    main()
