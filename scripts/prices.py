#!/usr/bin/env python3
"""Snapshot poe.ninja PoE2 prices for one league into data/market/.

Usage: python3 -I scripts/prices.py [auto | "<League Name>"]
  auto (the default) asks poe.ninja which leagues it indexes and takes the first challenge league.
  Permanent leagues (Standard, Hardcore) are skipped: Eric does not play them (2026-12-11). With no
  challenge league indexed, auto writes nothing. Name a league to snapshot it anyway.

Writes two snapshots:
  ninja-<league>.jsonl          exchange items (currency, fragments, runes, essences, omens, ...)
  ninja-<league>-uniques.jsonl  unique items from public stash listings (weapons, armour, jewels, ...)
each with a .meta.json (time, divine rates, row count).

Prices are a point-in-time snapshot for judging whether a craft or purchase is worth it.
They are NOT game data: never use them to decide what an item does.
Uses only the endpoints poe.ninja documents for third-party use (https://poe.ninja/docs/api).
"""
import json, sys, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from common import write_jsonl, write_json  # noqa: E402

EXCHANGE_TYPES = ["Currency", "Fragments", "Runes", "Essences", "SoulCores", "Idols", "Expedition", "Delirium",
                  "Breach", "Ritual", "UncutGems", "LineageSupportGems", "Abyss",
                  "Verisium", "Forgemarks"]  # the last two found 2026-12-28: alloys, crests, Verisium; reforging hides, irons, golds, vials
# Type names checked against the API on 2026-12-10 (others return 404).
UNIQUE_TYPES = ["UniqueWeapons", "UniqueArmours", "UniqueAccessories", "UniqueJewels", "UniqueFlasks",
                "UniqueCharms", "UniqueTablets", "UniqueSanctumRelics"]
API = "https://poe.ninja/poe2/api/economy/"
UA = "poe2-data-fetch/1.1 (personal build-planning dataset; a few requests per run)"


def get(path, **params):
    url = API + path + ("?" + urllib.parse.urlencode(params) if params else "")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())


PERMANENT = {"Standard", "Hardcore"}  # skipped by auto (Eric, 2026-12-11)


def pick_league(arg):
    if arg and arg != "auto":
        return arg
    leagues = get("leagues")
    print("poe.ninja leagues:", ", ".join(l["name"] for l in leagues))
    current = [l["name"] for l in leagues if l["name"] not in PERMANENT]
    return current[0] if current else None


def exchange(league):
    rows, rates = [], {}
    for t in EXCHANGE_TYPES:
        try:
            d = get("exchange/current/overview", league=league, type=t)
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
    rows.sort(key=lambda r: (r["category"], -(r["divine_value"] or 0), r["id"]))
    return rows, rates


def uniques(league):
    rows, rates = [], {}
    for t in UNIQUE_TYPES:
        try:
            d = get("stash/current/item/overview", league=league, type=t)
        except Exception as e:  # noqa: BLE001
            print("skip", t, e); continue
        rates = d.get("core", {}).get("rates", rates)
        for line in d.get("lines", []):
            rows.append({"category": t, "id": line.get("detailsId"), "name": line.get("name"),
                         "base": line.get("baseType"), "corrupted": bool(line.get("corrupted")),
                         "divine_value": line.get("primaryValue"),
                         "listing_count": line.get("listingCount"),
                         "change_7d_pct": (line.get("sparkLine") or {}).get("totalChange")})
        time.sleep(0.5)
    rows.sort(key=lambda r: (r["category"], r["name"] or "", r["id"] or "", -(r["divine_value"] or 0)))
    return rows, rates


def save(name, league, rows, rates, source):
    out = ROOT / "data" / "market"
    write_jsonl(out / f"{name}.jsonl", rows)
    write_json(out / f"{name}.meta.json", {
        "league": league, "fetched_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "rates_per_divine": rates, "source": source, "rows": len(rows)})
    print(len(rows), "rows ->", f"data/market/{name}.jsonl")


def main():
    league = pick_league(sys.argv[1] if len(sys.argv) > 1 else "auto")
    if not league:
        print("no challenge league on poe.ninja yet; Standard and Hardcore are skipped, nothing written")
        return
    slug = league.lower().replace(" ", "-")
    rows, rates = exchange(league)
    if rows:
        save(f"ninja-{slug}", league, rows, rates, "https://poe.ninja/poe2/economy")
    else:
        print("no exchange rows for", league, "(not indexed yet?); kept the old snapshot")
    urows, urates = uniques(league)
    if urows:
        save(f"ninja-{slug}-uniques", league, urows, urates or rates, "https://poe.ninja/poe2/economy (uniques)")
    else:
        print("no unique rows for", league, "(not indexed yet?); kept the old snapshot")


if __name__ == "__main__":
    main()
