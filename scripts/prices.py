#!/usr/bin/env python3
"""Snapshot poe.ninja PoE2 exchange prices for one league into data/market/.

Usage: python3 -I scripts/prices.py "<League Name>"
Prices are a point-in-time snapshot for judging whether a craft or purchase is worth it.
They are NOT game data: never use them to decide what an item does.
"""
import json, sys, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from common import write_jsonl, write_json  # noqa: E402

TYPES = ["Currency", "Fragments", "Runes", "Essences", "SoulCores", "Idols", "Expedition", "Delirium",
         "Breach", "Ritual", "UncutGems", "LineageSupportGems", "Abyss"]
BASE = "https://poe.ninja/poe2/api/economy/exchange/current/overview?league={}&type={}"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "poe2-data-fetch/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())


def main():
    league = sys.argv[1] if len(sys.argv) > 1 else "Standard"
    rows, rates = [], {}
    for t in TYPES:
        try:
            d = get(BASE.format(urllib.parse.quote(league), t))
        except Exception as e:  # noqa: BLE001
            print("skip", t, e); continue
        names = {i["id"]: i for i in d.get("items", [])}
        rates = d.get("core", {}).get("rates", rates)
        for line in d.get("lines", []):
            it = names.get(line["id"], {})
            rows.append({"category": t, "id": line["id"], "name": it.get("name"),
                         "divine_value": line.get("primaryValue"),
                         "volume_divine": line.get("volumePrimaryValue"),
                         "change_7d_pct": (line.get("sparkline") or {}).get("totalChange")})
        time.sleep(0.5)
    rows.sort(key=lambda r: (r["category"], -(r["divine_value"] or 0)))
    slug = league.lower().replace(" ", "-")
    out = ROOT / "data" / "market"
    write_jsonl(out / f"ninja-{slug}.jsonl", rows)
    write_json(out / f"ninja-{slug}.meta.json", {
        "league": league, "fetched_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "rates_per_divine": rates, "source": "https://poe.ninja/poe2/economy", "rows": len(rows)})
    print(len(rows), "rows for", league)


if __name__ == "__main__":
    main()
