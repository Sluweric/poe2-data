#!/usr/bin/env python3
"""Estimate what a random modifier roll can give on a base.

  python3 -I scripts/odds.py "<base name>" <item level> [--prefix|--suffix] [--min-level N]
                             [--exclude GROUP,GROUP] [--top 30]

--min-level models Greater (35) / Perfect (50) Exalted/Chaos/Regal orbs, or 44/70 for Greater/Perfect
Transmutation and Augmentation, and 40 for Ancient bones (see docs/crafting/currency.md).
--exclude lists mod groups already on the item (an item cannot hold two mods of one group).

Pool membership comes from game data (exact). Weights come from Craft of Exile (estimates);
a tier without a known weight counts as weight 0 and is listed separately so you can see the gap.
Run without arguments to see this help.
"""
import argparse, json, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from common import read_jsonl  # noqa: E402

ATTR = {"str_armour": "STR", "dex_armour": "DEX", "int_armour": "INT", "str_dex_armour": "STR/DEX",
        "str_int_armour": "STR/INT", "dex_int_armour": "DEX/INT", "str_shield": "STR", "dex_shield": "DEX",
        "str_dex_shield": "STR/DEX", "str_int_shield": "STR/INT"}
CLASS_FILE = {"Body Armour": "Body_Armours", "Helmet": "Helmets", "Gloves": "Gloves", "Boots": "Boots",
              "Shield": "Shields", "TowerShield": "Tower_Shields", "CrestShield": "Crest_Shields",
              "Targe": "Targes", "Buckler": "Bucklers", "Focus": "Foci", "Ring": "Rings", "Amulet": "Amulets",
              "Belt": "Belts", "Quiver": "Quivers", "Bow": "Bows", "Crossbow": "Crossbows", "Spear": "Spears",
              "Sceptre": "Sceptres", "Talisman": "Talismans", "Flail": "Flails", "Dagger": "Daggers",
              "Claw": "Claws", "Wand": "Wands", "Staff": "Staves", "Warstaff": "Quarterstaves",
              "One Hand Mace": "One_Hand_Maces", "Two Hand Mace": "Two_Hand_Maces", "One Hand Axe": "One_Hand_Axes",
              "Two Hand Axe": "Two_Hand_Axes", "One Hand Sword": "One_Hand_Swords",
              "Two Hand Sword": "Two_Hand_Swords", "Jewel": "Jewels", "LifeFlask": "Life_Flasks",
              "ManaFlask": "Mana_Flasks", "Charm": "Charms", "TrapTool": "Traps"}


def coe_base(b):
    cls = b["item_class"]
    if cls in ("TowerShield", "CrestShield", "Targe"):  # 1.0 shield classes; Craft of Exile still says "Shield (STR)" etc.
        cls = "Shield"
    if cls in ("Body Armour", "Helmet", "Gloves", "Boots", "Shield"):
        for t in b["tags"]:
            if t in ATTR:
                return f"{cls} ({ATTR[t]})"
        return None
    if cls == "Jewel":
        return b["name"].split()[-1] if b["name"].split()[-1] in ("Ruby", "Emerald", "Sapphire") else None
    return {"Warstaff": "Warstaff", "LifeFlask": "Life Flask", "ManaFlask": "Mana Flask"}.get(cls, cls)


def main():
    ap = argparse.ArgumentParser(usage=__doc__)
    ap.add_argument("base"); ap.add_argument("ilvl", type=int)
    ap.add_argument("--prefix", action="store_true"); ap.add_argument("--suffix", action="store_true")
    ap.add_argument("--min-level", type=int, default=0); ap.add_argument("--exclude", default="")
    ap.add_argument("--top", type=int, default=30)
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    a = ap.parse_args()
    bases = [b for b in read_jsonl(ROOT / "data/items/bases.jsonl") if b["name"].lower() == a.base.lower()]
    if not bases:
        sys.exit("unknown base name; search data/items/bases.jsonl")
    b = bases[0]
    pool_file = ROOT / "data/mods/pools" / f"{CLASS_FILE.get(b['item_class'], b['item_class'])}.json"
    pools = json.loads(pool_file.read_text(encoding="utf-8"))
    key = ",".join(b["tags"])
    pool = pools.get(key) or next((p for p in pools.values() if b["name"] in p["bases"]), None)
    if not pool:
        sys.exit(f"no pool for tags {key}")
    cb = coe_base(b)
    weights = {}
    for r in read_jsonl(ROOT / "data/mods/weights-coe.jsonl"):
        if r["coe_base"] == cb:
            weights[r["mod_id"]] = r["weight"]
    mods = {m["id"]: m for m in read_jsonl(ROOT / "data/mods/mods.jsonl")}
    excl = {g.strip() for g in a.exclude.split(",") if g.strip()}
    affixes = ["prefix"] if a.prefix else ["suffix"] if a.suffix else ["prefix", "suffix"]
    rows, unknown = [], []
    for aff in affixes:
        for grp, tiers in pool["mods"].get(aff, {}).items():
            if grp in excl:
                continue
            for mid, lvl in tiers.items():
                if lvl > a.ilvl or lvl < a.min_level:
                    continue
                w = weights.get(mid)
                txt = mods.get(mid, {}).get("text", mid).replace("\n", " / ")
                if w is None:
                    unknown.append((aff, grp, mid, lvl, txt)); continue
                rows.append((aff, grp, mid, lvl, w, txt))
    total = sum(r[4] for r in rows) or 1
    by_group = defaultdict(int)
    for r in rows:
        by_group[(r[0], r[1])] += r[4]
    print(f"{b['name']} ({b['item_class']}, weights from Craft of Exile base '{cb}'), ilvl {a.ilvl}, "
          f"min mod level {a.min_level}, affixes {affixes}")
    print(f"total weight {total}; {len(rows)} weighted tiers, {len(unknown)} tiers with unknown weight\n")
    print("chance  group (affix)")
    for (aff, grp), w in sorted(by_group.items(), key=lambda kv: -kv[1])[:a.top]:
        best = max((r for r in rows if r[1] == grp and r[0] == aff), key=lambda r: r[3])
        print(f"{100 * w / total:6.2f}% {grp} ({aff})  best tier here: lvl {best[3]} {best[5]}")
    if unknown:
        print("\nunknown weight (not counted):")
        for u in unknown[:15]:
            print(f"  {u[0]} {u[1]} lvl {u[3]}: {u[4]}")


if __name__ == "__main__":
    main()
