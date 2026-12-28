#!/usr/bin/env python3
"""Unique upgrades at the Verisium Anvil: recipes from poe2db, profit from the poe.ninja snapshots.

  python3 -I scripts/forging.py fetch                       # recipes -> data/items/unique-forging.jsonl
  python3 -I scripts/forging.py profit [--min-listings 60] [--max-cost 350] [--min-profit 50]
                                            [--haircut 25] [--max-drop 40] [--top 40]

A recipe keeps the unique's own modifiers and swaps its base (Runeforged or Runemastered). Cost = plain unique +
Verisium or Exceptional Verisium + one Crest, plus the first forge where a recipe starts from the Runeforged base.
Prices are poe.ninja asking prices (data/market/), in Exalted Orbs. Listings are not sales: check the trade
site for the live price and how fast the item sells before buying. Corrupted uniques cannot be forged.
--haircut sells that many percent under the asking price; --max-drop hides items whose price fell more in 7 days.
"""
import argparse, html, json, re, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from common import read_jsonl, write_jsonl  # noqa: E402

OUT = ROOT / "data/items/unique-forging.jsonl"
MARKET = ROOT / "data/market"
CRESTS = ["Medveds_Crest_of_the_Circle", "Voranas_Crest_of_the_Scythe", "Uhtreds_Crest_of_the_Chalice",
          "Olroths_Crest_of_the_Sun"]  # every unique recipe uses exactly one crest, so these four pages hold them all
TOKEN = re.compile(r'href="((?:Runeforged|Runemastered)_[^"]+)"[^>]*>|<div class="mt-2">Runeforging:')
LINK = re.compile(r'<a class="([^"]*)"[^>]*?>([^<]*(?:<img[^>]*>)?[^<]*)</a>\s*'
                  r'(?:<span class="itemQuantity">([\d,]+)</span>)?')


def fetch():
    rows = {}  # keyed, because poe2db repeats a featured recipe on several pages
    for page in CRESTS:
        req = urllib.request.Request("https://poe2db.tw/us/" + page, headers={"User-Agent": "poe2-data-fetch/1.0"})
        with urllib.request.urlopen(req, timeout=120) as r:
            s = r.read().decode("utf-8", "replace")
        raw = ROOT / "raw/poe2db"
        raw.mkdir(parents=True, exist_ok=True)
        (raw / f"{page}.html").write_text(s, encoding="utf-8")
        result, n = None, 0
        for m in TOKEN.finditer(s):
            if m[1]:
                result = html.unescape(m[1]).replace("_", " ")
                continue
            seg = s[m.end():s.find("</div>", m.end())]
            row = {"unique": None, "from_base": None, "to_base": result, "cost": {}}
            for cls, text, qty in LINK.findall(seg):
                name = html.unescape(re.sub(r"<[^>]+>", "", text)).strip()
                if "UniqueItem" in cls:
                    row["unique"] = name
                elif "whiteitem" in cls:
                    row["from_base"] = name
                elif "item_currency" in cls:
                    row["cost"][name] = int((qty or "1").replace(",", ""))
            if row["unique"] and row["to_base"]:
                rows[json.dumps(row, sort_keys=True)] = row
                n += 1
        print(page, n)
        time.sleep(1)
    rows = sorted(rows.values(), key=lambda r: (r["unique"], r["to_base"]))
    write_jsonl(OUT, rows)
    print(len(rows), "recipes ->", OUT.relative_to(ROOT))


def latest():
    metas = [p for p in MARKET.glob("ninja-*-uniques.meta.json")]
    return max(metas, key=lambda p: json.loads(p.read_text())["fetched_utc"]).name[:-len("-uniques.meta.json")]


def table():
    slug = latest()
    meta = json.loads((MARKET / f"{slug}.meta.json").read_text())
    ex = meta["rates_per_divine"]["exalted"]
    cur = {r["name"]: (r["divine_value"] or 0) * ex for r in read_jsonl(MARKET / f"{slug}.jsonl")}
    price = {}
    for r in read_jsonl(MARKET / f"{slug}-uniques.jsonl"):
        if not r["corrupted"]:
            price[(r["name"], r["base"])] = (r["divine_value"] * ex, r["listing_count"] or 0, r["change_7d_pct"])
    recipes = {(r["unique"], r["to_base"]): r for r in read_jsonl(OUT)}
    rows, missing = [], []
    for (name, to), r in recipes.items():
        need, frm = dict(r["cost"]), r["from_base"]
        if frm and frm.startswith("Runeforged") and (name, frm) in recipes:  # two-step: plain -> forged -> mastered
            first = recipes[(name, frm)]
            for k, v in first["cost"].items():
                need[k] = need.get(k, 0) + v
            frm = first["from_base"]
        if (name, to) not in price or (name, frm) not in price or any(k not in cur for k in need):
            missing.append((name, to))
            continue
        buy, supply, _ = price[(name, frm)]
        sell, listings, change = price[(name, to)]
        forge = sum(cur[k] * v for k, v in need.items())
        rows.append({"unique": name, "from": frm, "to": to, "buy": buy, "supply": supply, "forge": forge, "sell": sell,
                     "listings": listings, "change_7d": change, "profit": sell - buy - forge, "need": need})
    rows.sort(key=lambda r: -r["profit"])
    return rows, missing, meta, ex


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("fetch", "profit"):
        sys.exit(__doc__)
    if sys.argv[1] == "fetch":
        return fetch()
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd"); ap.add_argument("--min-listings", type=int, default=60)
    ap.add_argument("--max-cost", type=float, default=350); ap.add_argument("--min-profit", type=float, default=50)
    ap.add_argument("--haircut", type=float, default=25); ap.add_argument("--max-drop", type=float, default=40)
    ap.add_argument("--top", type=int, default=40)
    a = ap.parse_args()
    rows, missing, meta, ex = table()
    for r in rows:
        r["cost"] = r["buy"] + r["forge"]
        r["profit"] = r["sell"] * (1 - a.haircut / 100) - r["cost"]
    rows.sort(key=lambda r: -r["profit"])
    keep = [r for r in rows if r["listings"] >= a.min_listings and r["cost"] <= a.max_cost
            and r["profit"] >= a.min_profit and (r["change_7d"] or 0) >= -a.max_drop]
    print(f"{meta['league']}, prices {meta['fetched_utc']}, 1 divine = {ex:g} ex. {len(rows)} recipes priced, "
          f"{len(missing)} without a price, {len(keep)} pass the filters. All in ex; profit after a {a.haircut:g}% haircut")
    print(f"{'profit':>7} {'buy':>6} {'forge':>6} {'sell':>6} {'listed':>6} {'7d':>6}  unique -> base; materials")
    for r in keep[:a.top]:
        print(f"{r['profit']:7.0f} {r['buy']:6.1f} {r['forge']:6.0f} {r['sell']:6.0f} {r['listings']:6d} "
              f"{r['change_7d'] or 0:+5.0f}%  {r['unique']} -> {r['to']}; "
              + ", ".join(f"{v} {k}" for k, v in r["need"].items()))


if __name__ == "__main__":
    main()
