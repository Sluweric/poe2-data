#!/usr/bin/env python3
"""Compare ways to fill the one open prefix or suffix of a semi-finished rare: chance, cost, break-even sale price.

  python3 -I scripts/finish.py "<base>" <ilvl> prefix|suffix --want "<regex on mod text>" [--want-level N]
                               [--exclude GROUP,GROUP] [--buy EX] [--miss EX] [--both-open]
  python3 -I scripts/finish.py "Suede Boots" 82 prefix --want "increased Movement Speed" --want-level 55 --buy 50
  python3 -I scripts/finish.py "<base>" <ilvl> prefix|suffix        # no --want: list what can land there

--want       counts a mod as a hit when its text matches; --want-level drops tiers below that mod level.
--exclude    mod groups already on the item (they cannot roll twice).
--buy        price of the unfinished item, --miss what it still sells for after a failed try (default 0), both in ex.
--both-open  the other side has room too, so the side omen's price is added.

Rolls follow Craft of Exile weights (estimates). Bones: three options, one of them an exclusive desecrated mod on
ilvl 65+ where one exists (docs/crafting/special-systems.md); a lich omen makes that one a mod of that lich.
Exclusive mods are treated as equally likely, which is an assumption. Prices: latest snapshot in data/market/.
"""
import argparse, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from common import read_jsonl  # noqa: E402
from odds import CLASS_FILE, coe_base  # noqa: E402

JEWELLERY = ("Ring", "Amulet", "Belt")
ARMOUR = ("Body Armour", "Helmet", "Gloves", "Boots", "Shield", "TowerShield", "CrestShield", "Targe", "Buckler", "Focus")
LICH = {"Amanamu": "Omen of the Liege", "Ulaman": "Omen of the Sovereign", "Kurgal": "Omen of the Blackblooded"}
ORBS = [("Exalted Orb", 0), ("Greater Exalted Orb", 35), ("Perfect Exalted Orb", 50)]


def prices():
    metas = [p for p in (ROOT / "data/market").glob("ninja-*.meta.json") if "-uniques" not in p.name]
    p = max(metas, key=lambda q: json.loads(q.read_text())["fetched_utc"])
    meta = json.loads(p.read_text())
    ex = meta["rates_per_divine"]["exalted"]
    rows = read_jsonl(p.with_name(p.name.replace(".meta.json", ".jsonl")))
    return {r["name"]: (r["divine_value"] or 0) * ex for r in rows}, meta


def pools(base, ilvl, side, exclude):
    """-> normal [(group, level, weight, text)], exclusive [(lich, group, text)], count of tiers with no weight."""
    pool_file = ROOT / "data/mods/pools" / f"{CLASS_FILE.get(base['item_class'], base['item_class'])}.json"
    allp = json.loads(pool_file.read_text(encoding="utf-8"))
    pool = allp.get(",".join(base["tags"])) or next(p for p in allp.values() if base["name"] in p["bases"])
    cb = coe_base(base)
    weight = {r["mod_id"]: r["weight"] for r in read_jsonl(ROOT / "data/mods/weights-coe.jsonl") if r["coe_base"] == cb}
    mods = {m["id"]: m for m in read_jsonl(ROOT / "data/mods/mods.jsonl")}
    normal, unknown = [], 0
    for grp, tiers in pool["mods"].get(side, {}).items():
        for mid, lvl in tiers.items():
            if grp in exclude or lvl > ilvl:
                continue
            if mid not in weight:
                unknown += 1
                continue
            normal.append((grp, lvl, weight[mid], mods.get(mid, {}).get("text", mid).replace("\n", " / ")))
    tags = set(base["tags"])
    excl = []
    for m in mods.values():
        lich = next((l for l in LICH if l in (m.get("affix") or "")), None)
        if m["domain"] == "desecrated" and lich and m["type"] == side and ilvl >= 65 and tags & set(m["spawn_tags"]) \
                and not tags & set(m["blocked_tags"]) and not exclude & set(m["groups"]):
            excl.append((lich, m["groups"][0], m["text"].replace("\n", " / ")))
    return normal, excl, unknown


def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    ap = argparse.ArgumentParser(usage=__doc__)
    ap.add_argument("base"); ap.add_argument("ilvl", type=int); ap.add_argument("side", choices=("prefix", "suffix"))
    ap.add_argument("--want"); ap.add_argument("--want-level", type=int, default=0)
    ap.add_argument("--exclude", default=""); ap.add_argument("--buy", type=float); ap.add_argument("--miss", type=float, default=0)
    ap.add_argument("--both-open", action="store_true")
    a = ap.parse_args()
    base = next((b for b in read_jsonl(ROOT / "data/items/bases.jsonl") if b["name"].lower() == a.base.lower()), None)
    if not base:
        sys.exit("unknown base name; search data/items/bases.jsonl")
    normal, excl, unknown = pools(base, a.ilvl, a.side, {g.strip() for g in a.exclude.split(",") if g.strip()})
    price, meta = prices()
    print(f"{base['name']} ({base['item_class']}) ilvl {a.ilvl}, open {a.side}; prices {meta['fetched_utc']}; "
          f"{unknown} tiers without a known weight are left out")
    if not a.want:
        total = sum(n[2] for n in normal) or 1
        for g, l, w, t in sorted(normal, key=lambda n: (n[0], -n[1])):
            print(f"  {100 * w / total:5.2f}%  {g} lvl {l}: {t}")
        for l, g, t in sorted(excl):
            print(f"  {l:8} {g}: {t}")
        return
    rx = re.compile(a.want, re.I)

    def chance(minimum):
        rows = [n for n in normal if n[1] >= minimum]
        total = sum(n[2] for n in rows)
        return sum(n[2] for n in rows if rx.search(n[3]) and n[1] >= a.want_level) / total if total else 0

    word = "Sinistral" if a.side == "prefix" else "Dextral"
    out = []
    for orb, minimum in ORBS:
        if a.ilvl >= minimum:
            need = [orb] + ([f"Omen of {word} Exaltation"] if a.both_open else [])
            out.append((chance(minimum), need))
    cls = base["item_class"]
    kind = "Collarbone" if cls in JEWELLERY else "Rib" if cls in ARMOUR else "Jawbone"
    for grade, minimum in (("Preserved", 0), ("Ancient", 40)):
        p = chance(minimum)
        for lich, omen in [(None, None)] + ([] if kind == "Rib" else list(LICH.items())):
            opts = [e for e in excl if lich in (None, e[0])]
            if lich and not opts:
                continue
            q = sum(bool(rx.search(e[2])) for e in opts) / len(opts) if opts else 0
            hit = 1 - (1 - p) ** (2 if opts else 3) * (1 - q)
            need = [f"{grade} {kind}"] + ([omen] if omen else []) + ([f"Omen of {word} Necromancy"] if a.both_open else [])
            out.append((hit, need))
    print(f"{'chance':>7} {'cost':>6} {'break-even sale' if a.buy is not None else 'cost per hit':>16}  materials (ex)")
    rank = lambda o: ((a.buy or 0) + sum(price.get(n, 1) for n in o[1]) - (1 - o[0]) * a.miss) / max(o[0], 1e-9)  # noqa: E731
    for hit, need in sorted(out, key=rank):
        cost = sum(price.get(n, 1) for n in need)  # the Exalted Orb itself is the unit, so it has no row
        print(f"{100 * hit:6.1f}% {cost:6.1f} {rank((hit, need)) if hit else float('inf'):16.0f}  {' + '.join(need)}")


if __name__ == "__main__":
    main()
