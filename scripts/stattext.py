"""Game stat ids: map displayed stat text back to stat ids, and classify a stat id by how it scales.

Stat ids are the game's own keys (e.g. `fire_damage_+%`). Mods and gems carry them in the export; tree nodes
and uniques only have text, so build.py maps their text back with the game's translation files
(raw/<label>/repoe/stat_translations/*.json). Matching is exact on the text pattern, numbers aside.

classify() reads a stat id's words (`+%_final` = more, `+%` = increased, `added` = flat, ...). It is a derived
guide for searching and for "what can scale this skill"; Path of Building (scripts/pob.py) is the exact check.
"""
import json, re
from pathlib import Path

from common import clean

NUM = r"[+-]?(?:\(\s*-?\d+(?:\.\d+)?\s*(?:-|to)\s*-?\d+(?:\.\d+)?\s*\)|\d+(?:\.\d+)?)"
_NUM_RX = re.compile(NUM)
_PH_RX = re.compile(r"[+-]?\{(\d+)\}")

# inverse of the game's display handlers (display value -> stored stat value)
INVERSE = {
    "negate": lambda v: -v, "double": lambda v: v / 2, "negate_and_double": lambda v: -v / 2,
    "divide_by_one_hundred": lambda v: v * 100, "divide_by_one_hundred_2dp_if_required": lambda v: v * 100,
    "divide_by_one_hundred_2dp": lambda v: v * 100, "divide_by_one_hundred_0dp": lambda v: v * 100,
    "divide_by_one_hundred_1dp": lambda v: v * 100, "divide_by_one_hundred_and_negate": lambda v: -v * 100,
    "divide_by_ten_1dp_if_required": lambda v: v * 10, "divide_by_ten_1dp": lambda v: v * 10,
    "divide_by_ten_0dp": lambda v: v * 10, "divide_by_two_0dp": lambda v: v * 2, "divide_by_three": lambda v: v * 3,
    "divide_by_four": lambda v: v * 4, "divide_by_five": lambda v: v * 5, "divide_by_fifty": lambda v: v * 50,
    "divide_by_fifteen_0dp": lambda v: v * 15, "times_twenty": lambda v: v / 20, "multiply_by_four": lambda v: v / 4,
    "milliseconds_to_seconds": lambda v: v * 1000, "milliseconds_to_seconds_0dp": lambda v: v * 1000,
    "milliseconds_to_seconds_1dp": lambda v: v * 1000, "milliseconds_to_seconds_2dp": lambda v: v * 1000,
    "milliseconds_to_seconds_2dp_if_required": lambda v: v * 1000, "deciseconds_to_seconds": lambda v: v * 10,
    "per_minute_to_per_second": lambda v: v * 60, "per_minute_to_per_second_0dp": lambda v: v * 60,
    "per_minute_to_per_second_1dp": lambda v: v * 60, "per_minute_to_per_second_2dp": lambda v: v * 60,
    "per_minute_to_per_second_2dp_if_required": lambda v: v * 60, "add_one": lambda v: v - 1,
    "subtract_one": lambda v: v + 1, "plus_two_hundred": lambda v: v - 200,
}
FILES = ["passive_skill_stat_descriptions", "stat_descriptions", "skill_stat_descriptions",
         "gem_stat_descriptions", "meta_gem_stat_descriptions"]


def skeleton(text):
    """Text with every number (or range) replaced by #, signs dropped, spacing normalised, lower case."""
    s = _NUM_RX.sub("#", clean(text))
    return re.sub(r"\s+", " ", s).strip().lower()


def _num(tok):
    tok = tok.strip().lstrip("+")
    neg = tok.startswith("-(")
    m = re.match(r"-?\(\s*(-?[\d.]+)\s*(?:-|to)\s*(-?[\d.]+)\s*\)", tok)
    if m:
        a, b = float(m.group(1)), float(m.group(2))
        return (-a, -b) if neg else (a, b)
    v = float(tok)
    return v, v


class Translator:
    """Reverse lookup: displayed line -> [{"id", "min", "max"}] using the game's translation templates."""

    def __init__(self, trans_dir):
        self.index, self.templates = {}, {}
        for f in FILES:
            p = Path(trans_dir) / f"{f}.json"
            if not p.exists():
                continue
            for t in json.loads(p.read_text(encoding="utf-8")):
                for e in t.get("English") or []:
                    tpl = clean(e.get("string") or "")
                    if not tpl:
                        continue
                    for sid in t["ids"]:
                        self.templates.setdefault(sid, tpl)
                    # placeholders -> index, numbers written into the template -> None (literal)
                    marked = _PH_RX.sub(lambda m: "\x00" + m.group(1) + "\x00", tpl)
                    order, parts = [], re.split(r"(\x00\d+\x00|" + NUM + ")", marked)
                    for part in parts[1::2]:
                        order.append(int(part.strip("\x00")) if part.startswith("\x00") else None)
                    sk = "".join(p if i % 2 == 0 else "#" for i, p in enumerate(parts))
                    sk = re.sub(r"\s+", " ", sk).strip().lower()
                    self.index.setdefault(sk, []).append(
                        {"ids": t["ids"], "order": order, "handlers": e.get("index_handlers") or [],
                         "fmt": e.get("format") or []})

    known = frozenset()  # stat ids that real item mods use; set by build.py

    def pick(self, cands, context):
        """Several templates can print the same text (base_strength / additional_strength, global / local crit).
        Prefer ids that item mods really use, then local_ stats on weapons and armour ("local") and
        non-local ones elsewhere ("global"), then translation-file order (passive descriptions first)."""
        def score(c):
            ids = c["ids"]
            sc = 2 if all(i in self.known for i in ids) else 0
            is_local = any(i.startswith("local_") for i in ids)
            if context == "local":
                sc += 1 if is_local else 0
            elif context == "global":
                sc -= 1 if is_local else 0
            return -sc
        return sorted(cands, key=score)[0]  # stable: ties keep file order

    def match(self, line, context=None):
        """Return stat ids with values for one displayed line, or None when no template fits.
        context: "local" (weapon/armour item), "global" (tree, jewellery, jewels) or None."""
        text = clean(line)
        cands = self.index.get(skeleton(text))
        if not cands:
            return None
        nums = [_num(m.group(0)) for m in _NUM_RX.finditer(text)]
        c = self.pick(cands, context) if len(cands) > 1 else cands[0]
        out, seen = [], set()
        for pos, idx in enumerate(c["order"]):
            if idx is None or idx >= len(c["ids"]) or pos >= len(nums):
                continue
            lo, hi = nums[pos]
            for h in (c["handlers"][idx] if idx < len(c["handlers"]) else []):
                f = INVERSE.get(h)
                if f:
                    lo, hi = f(lo), f(hi)
            lo, hi = sorted((lo, hi))
            out.append({"id": c["ids"][idx], "min": _tidy(lo), "max": _tidy(hi)})
            seen.add(c["ids"][idx])
        if not out and not any(i is not None for i in c["order"]):  # text-only stat ("Dodge Roll avoids all Hits"): flag-type stat, value 1
            out = [{"id": c["ids"][0], "min": 1, "max": 1}]
        return out


def _tidy(v):
    v = round(v, 4)
    return int(v) if v == int(v) else v


# ---------------------------------------------------------------- classification
DAMAGE_TYPES = ["physical", "fire", "cold", "lightning", "chaos"]
SCOPES = {  # stat-id word -> scope (what the stat is restricted to)
    "spell": "spell", "spells": "spell", "attack": "attack", "attacks": "attack", "melee": "melee",
    "projectile": "projectile", "projectiles": "projectile", "area": "area", "minion": "minion",
    "minions": "minion", "totem": "totem", "trap": "trap", "bow": "bow", "crossbow": "crossbow",
    "spear": "spear", "mace": "mace", "sword": "sword", "axe": "axe", "dagger": "dagger", "claw": "claw",
    "flail": "flail", "staff": "quarterstaff", "quarterstaff": "quarterstaff", "wand": "wand",
    "sceptre": "sceptre", "unarmed": "unarmed", "ignite": "ignite", "bleeding": "bleed", "bleed": "bleed",
    "poison": "poison", "shock": "shock", "freeze": "freeze", "chill": "chill", "curse": "curse",
    "herald": "herald", "warcry": "warcry", "aura": "aura", "channelling": "channelling", "strike": "strike",
    "slam": "slam", "companion": "companion", "storm": "storm", "nova": "nova", "remnant": "remnant",
    "offering": "offering", "invocation": "invocation", "shapeshift": "shapeshift", "plant": "plant",
    "grenade": "grenade", "barrage": "barrage", "thorns": "thorns", "stun": "stun", "ally": "ally",
    "allies": "ally", "shield": "shield", "flask": "flask", "charm": "charm", "reflect": "reflect",
    "retaliation": "retaliation", "detonate": "detonate", "exposure": "exposure", "pin": "pin", "pinned": "pin", "two_handed": "two_handed",
}
DOT_WORDS = {"damage_over_time", "dot", "degeneration", "ailment"}


def classify(stat_id):
    """Derived: kind of scaling, damage types and scopes, from the stat id's words.

    kind: added, increased, more, extra_as, conversion, penetration, crit_chance, crit_damage, speed, gem_level
    (the damage layers), defence, damage_taken, map (waystone/monster modifiers), other.
    scopes: what the stat is limited to (spell, attack, projectile, minion, ignite, ...). A stat applies to a skill
    when the skill has every scope the stat names."""
    s = stat_id.lower().replace("critical_strike", "critical")  # old name for Critical Hit
    words = set(re.split(r"[^a-z]+", s))
    dts = [d for d in DAMAGE_TYPES if d in words]
    if "elemental" in words:
        dts = sorted(set(dts) | {"fire", "cold", "lightning"})
    scopes = {v for k, v in SCOPES.items() if k in words or "_" in k and k in s}
    if any(w in s for w in DOT_WORDS):
        scopes.add("damage_over_time")
    damage = "damage" in words
    final = "+%_final" in s
    if s.startswith("map_") or words & {"map", "monster", "monsters"}:
        kind = "map"
    elif "taken" in words:
        kind = "damage_taken"
    elif ("resistance" in words or "resist" in words) and ("maximum" in words or not damage) \
            and "penetrate" not in s and "penetration" not in s:
        kind = "defence"
    elif damage and final:
        kind = "more"
    elif "penetrat" in s or ("resistance" in words and ("enemy" in words or "ignore" in words)):
        kind = "penetration"
    elif damage and "gain" in words and ("as" in words or "extra" in words):
        kind = "extra_as"
    elif damage and ("convert" in s or "conversion" in s):
        kind = "conversion"
    elif "critical" in words and ("multiplier" in words or "bonus" in words):
        kind = "crit_damage"
    elif "critical" in words and "chance" in words:
        kind = "crit_chance"
    elif re.search(r"(attack|cast|skill|action)_speed", s):
        kind = "speed"
    elif damage and "+%" not in s and ("added" in words or "adds" in words
                                        or re.search(r"(^|_)(min|max)imum_[a-z_]*damage", s)):
        kind = "added"
    elif damage and "+%" in s:
        kind = "increased"
    elif words & {"armour", "evasion", "block", "deflect", "life", "ward"} or "energy_shield" in s:
        kind = "defence"
    elif ("level" in words and "gem" in words) or "skill_level" in s or "level_of_all" in s:
        kind = "gem_level"
    else:
        kind = "other"
    return {"kind": kind, "damage_types": dts, "scopes": sorted(scopes)}


# ---------------------------------------------------------------- classification from Path of Building
# PoB turns each stat into its own modifiers: a name (FireDamage, CritChance, PhysicalMin), a type (INC, MORE,
# BASE, LIST, FLAG), ModFlags (Spell, Attack, Projectile, weapon types) and KeywordFlags (Hit, Ailment, Minion),
# plus condition tags. That is the logic its damage math uses, so it beats reading the stat id's words.
POB_DTYPE = [("Physical", "physical"), ("Fire", "fire"), ("Cold", "cold"), ("Lightning", "lightning"),
             ("Chaos", "chaos")]
POB_SCOPE = {"Attack": "attack", "Spell": "spell", "Hit": "hit", "Dot": "damage_over_time", "Melee": "melee",
             "Area": "area", "Projectile": "projectile", "Ailment": "ailment", "Thorns": "thorns",
             "Axe": "axe", "Bow": "bow", "Claw": "claw", "Dagger": "dagger", "Mace": "mace", "Staff": "quarterstaff",
             "Warstaff": "quarterstaff", "Sword": "sword", "Wand": "wand", "Unarmed": "unarmed", "Crossbow": "crossbow",
             "Flail": "flail", "Spear": "spear", "Talisman": "talisman", "Aura": "aura", "Curse": "curse",
             "Warcry": "warcry", "Trap": "trap", "Mine": "mine", "Totem": "totem", "Minion": "minion",
             "Poison": "poison", "Bleed": "bleed", "Ignite": "ignite", "Arrow": "bow", "Brand": "brand"}
SKIP_FLAGS = {"WeaponMask", "SourceMask", "MeleeHit", "MatchAll", "Cast",
              "Physical", "Fire", "Cold", "Lightning", "Chaos", "PhysicalDot", "FireDot", "ColdDot",
              "LightningDot", "ChaosDot", "Movement", "Vaal", "Fishing"}
DEFENCE_NAMES = ("Life", "Mana", "EnergyShield", "Armour", "Evasion", "Ward", "Block", "Deflect", "Resist",
                 "StunThreshold", "Spirit", "Recoup", "Leech", "Regen", "Recovery", "Ailment" + "Threshold")


def _pob_kind(name, typ):
    if name.startswith("Enemy") or name in ("EnemyModifier",):
        return "enemy"
    if "DamageTaken" in name or name.startswith("TakenFrom"):
        return "damage_taken"
    if "ConvertTo" in name:
        return "conversion"
    if "GainAs" in name and "Damage" in name:
        return "extra_as"
    if name.endswith("Penetration") or "PenetratesResist" in name:
        return "penetration"
    if name in ("CritChance", "SpellCritChance"):
        return "crit_chance"
    if name in ("CritMultiplier", "CritDamageBonus"):
        return "crit_damage"
    if name == "Speed" or name.endswith("Speed") and name[:-5] in ("Attack", "Cast", "Warcry", "Skill"):
        return "speed"
    if name in ("Str", "Dex", "Int", "StrDex", "StrInt", "DexInt", "StrDexInt", "AllAttributes"):
        return "attribute"
    if name == "GemProperty" or name.endswith("GemLevel") or name == "SupportedGemProperty":
        return "gem_level"
    if re.fullmatch(r"(Physical|Fire|Cold|Lightning|Chaos|Elemental)?(Min|Max)", name) and typ == "BASE":
        return "added"
    if name.endswith("Damage") or name == "Damage":
        return {"INC": "increased", "MORE": "more"}.get(typ, "other")
    if any(name.startswith(d) or name.endswith(d) for d in DEFENCE_NAMES):
        return "defence"
    return "other"


def classify_pob(mods):
    """kind, damage types, scopes and conditions from PoB's modifiers for one stat (None if nothing usable)."""
    mods = [m for m in mods or [] if m.get("name")]
    if not mods:
        return None
    m, extra_scope = mods[0], set()
    if m.get("inner") and m["name"] in ("MinionModifier", "EnemyModifier"):
        # the wrapped mod is what minions (or enemies) get
        extra_scope = {"minion"} if m["name"] == "MinionModifier" else set()
        mods = [x["inner"] if x.get("inner") else x for x in mods]
        if m["name"] == "EnemyModifier":
            mods = [{**x, "name": "Enemy" + x["name"]} for x in mods]
        m = mods[0]
    kinds = {_pob_kind(x["name"], x.get("type")) for x in mods}
    kind = _pob_kind(m["name"], m.get("type"))
    if len(kinds) > 1 and "added" in kinds:
        kind = "added"
    name = " ".join(x["name"] for x in mods)
    dts = sorted({d for k, d in POB_DTYPE if k in name} | ({"fire", "cold", "lightning"} if "Elemental" in name else set()))
    scopes = set(extra_scope)
    for x in mods:
        for f in (x.get("flags") or []) + (x.get("keyword_flags") or []):
            if f not in SKIP_FLAGS and f in POB_SCOPE:
                scopes.add(POB_SCOPE[f])
            elif f.startswith("Weapon") and f != "WeaponMask":
                scopes.add("weapon")  # hits with a weapon (one/two handed, melee, ranged): attacks
            elif f not in SKIP_FLAGS:
                scopes.add(f.lower())  # unknown flag: keep it, so the stat is not taken as unconditional
    conds = []
    for t in m.get("tags") or []:
        typ = t.get("type")
        if typ in ("Global", "GlobalEffect"):
            continue
        what = t.get("var") or t.get("actor") or t.get("stat") or t.get("skillName") or t.get("slotName") or ""
        if typ == "SkillType" and t.get("skillType") is not None:
            what = f"type#{t['skillType']}"
        conds.append(f"{typ}:{what}" if what else typ)
    return {"kind": kind, "damage_types": dts, "scopes": sorted(scopes), "conditions": sorted(set(conds)),
            "pob_mods": [{k: x.get(k) for k in ("name", "type", "flags", "keyword_flags")} for x in mods[:4]]}
