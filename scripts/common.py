"""Shared helpers for the build scripts."""
import json, re
from pathlib import Path

_LINK = re.compile(r"\[([^\]|]+)\|([^\]]+)\]")
_PLAIN = re.compile(r"\[([^\]|]+)\]")


def clean(s):
    """Turn game markup like [Hit|Hits] or [Strength] into plain text."""
    if not isinstance(s, str):
        return s
    s = _LINK.sub(lambda m: m.group(2), s)
    s = _PLAIN.sub(lambda m: m.group(1), s)
    return s.replace("\r", "").strip()


# Ordered keyword -> tag map. A tag is derived when any pattern matches (word-ish, case-insensitive).
TAG_PATTERNS = {
    "fire": r"\bfire\b|\bignite", "cold": r"\bcold\b|\bfreez|\bchill", "lightning": r"\blightning\b|\bshock|electrocut",
    "chaos": r"\bchaos\b|\bwither", "physical": r"\bphysical\b", "elemental": r"\belemental\b",
    "critical": r"\bcritical\b", "attack": r"\battacks?\b", "spell": r"\bspells?\b", "minion": r"\bminions?\b|companion",
    "projectile": r"\bprojectiles?\b", "area": r"\barea\b", "melee": r"\bmelee\b", "strike": r"\bstrike",
    "bow": r"\bbows?\b", "crossbow": r"\bcrossbows?\b|\bbolts?\b", "spear": r"\bspears?\b", "mace": r"\bmaces?\b",
    "sword": r"\bswords?\b", "axe": r"\baxes?\b", "dagger": r"\bdaggers?\b", "quarterstaff": r"\bquarterstav|\bquarterstaff",
    "flail": r"\bflails?\b", "wand": r"\bwands?\b", "staff": r"\bstav(e|es)\b|\bstaff\b", "sceptre": r"\bsceptres?\b",
    "shield": r"\bshields?\b", "block": r"\bblock", "armour": r"\barmour\b", "evasion": r"\bevasion|\bevade",
    "energy_shield": r"\benergy shield", "deflect": r"\bdeflect", "life": r"\blife\b", "mana": r"\bmana\b",
    "spirit": r"\bspirit\b", "resistance": r"\bresistances?\b", "ailment": r"\bailments?\b",
    "ignite": r"\bignit", "shock": r"\bshock", "freeze": r"\bfreez", "chill": r"\bchill", "poison": r"\bpoison",
    "bleed": r"\bbleed", "curse": r"\bcurses?\b|\bhex", "mark": r"\bmarks?\b", "totem": r"\btotems?\b",
    "trap": r"\btraps?\b", "herald": r"\bherald", "aura": r"\bauras?\b", "flask": r"\bflasks?\b", "charm": r"\bcharms?\b",
    "attack_speed": r"\battack speed", "cast_speed": r"\bcast speed", "skill_speed": r"\bskill speed",
    "movement": r"\bmovement speed", "damage_over_time": r"damage over time|\bdot\b", "leech": r"\bleech",
    "regeneration": r"\bregenerat", "recoup": r"\brecoup", "stun": r"\bstun", "daze": r"\bdaze",
    "armour_break": r"\bbreak", "warcry": r"\bwarcr", "charges": r"\b(power|frenzy|endurance) charges?\b|\bcharges\b",
    "strength": r"\bstrength\b", "dexterity": r"\bdexterity\b", "intelligence": r"\bintelligence\b",
    "accuracy": r"\baccuracy\b", "duration": r"\bduration\b", "cooldown": r"\bcooldown", "exposure": r"\bexposure",
    "penetration": r"\bpenetrat", "conversion": r"\bconvert", "extra_damage": r"\bas extra\b", "presence": r"\bpresence\b",
    "glory": r"\bglory\b", "reservation": r"\breserv", "cost": r"\bcost\b|\bcosts\b", "impale": r"\bimpal",
    "pin": r"\bpin\b|\bpinned", "projectile_speed": r"projectile speed", "jewel": r"\bjewels?\b",
    "invocation": r"\binvocat|\benergy\b", "shapeshift": r"\bshapeshift|\bbear\b|\bwyvern\b|\bwolf\b",
    "plant": r"\bplant", "infusion": r"\binfusion", "combo": r"\bcombo\b", "rage": r"\brage\b",
    "blind": r"\bblind", "slow": r"\bslow", "hazard": r"\bhazard", "remnant": r"\bremnant",
}
_COMPILED = {t: re.compile(p, re.I) for t, p in TAG_PATTERNS.items()}


def derive_tags(text):
    return sorted(t for t, rx in _COMPILED.items() if rx.search(text or ""))


def write_jsonl(path, rows):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n")


def write_json(path, obj, indent=1):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    txt = json.dumps(obj, ensure_ascii=False, indent=indent, separators=None if indent else (",", ":"))
    path.write_text(txt + "\n", encoding="utf-8", newline="\n")


def read_jsonl(path):
    with Path(path).open(encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]
