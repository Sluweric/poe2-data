#!/usr/bin/env python3
"""Find jewel crafts with a fixed result that sell for more than they cost. Steps: docs/crafting/finding-crafts.md

  craft_scan.py sets                       the sets in sources/crafting/craft-scan.json
  craft_scan.py plan <set> [<set> ...]     prints the craftScan(...) call for the browser (scripts/craft-scan.js)
  craft_scan.py rank <file|->              reads craftRows() lines (ex), ranks it, saves it to data/market/craft-scan.jsonl
  craft_scan.py gone <file.json|->         adds craftGone() output to the saved rows
  craft_scan.py list                       ranks the saved rows again
  craft_scan.py links "<craft name>"       trade site links for buying the base and for comparing finished ones

Buy price = 3rd cheapest base, sell price = 5th cheapest finished item minus 10%: the very cheapest are bait or gone.
"""
import base64, datetime, gzip, json, math, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = os.path.join(ROOT, "sources", "crafting", "craft-scan.json")
MARKET = os.path.join(ROOT, "data", "market")
SAVED = os.path.join(MARKET, "craft-scan.jsonl")
SLUG = "ninja-conquerors-of-wraeclast"


def prices():
    meta = json.load(open(os.path.join(MARKET, SLUG + ".meta.json"), encoding="utf-8"))
    ex = meta["rates_per_divine"]["exalted"]
    rows = [json.loads(line) for line in open(os.path.join(MARKET, SLUG + ".jsonl"), encoding="utf-8")]
    rates = {"exalted": 1, "divine": round(ex, 1), "chaos": round(ex / meta["rates_per_divine"]["chaos"], 2)}
    return meta, rates, {r["name"]: (r["divine_value"] or 0) * ex for r in rows}


def plan(names):
    cfg = json.load(open(CONFIG, encoding="utf-8"))
    meta, rates, price = prices()
    sets, crafts = [], 0
    for name in names:
        s = cfg["sets"][name]
        add, side = cfg["finishers"][s["finisher"]][s["jewel"]]
        good = {g: cfg["stats"][g] for g in s["good"] if g != add}
        crafts += math.comb(len(good), 2)
        sets.append([name, s["jewel"], s["finisher"], cfg["stats"][add], side, round(price[s["finisher"]], 1), good])
    print(f"prices from {meta['fetched_utc']}; {crafts} crafts", file=sys.stderr)
    if crafts > 45:
        print("More than 45 crafts: split it into two runs.", file=sys.stderr)
    print("craftScan(" + json.dumps({"league": meta["league"], "rates": rates, "sets": sets}, separators=(",", ":")) + ")")


def at(values, i):
    return values[min(i, len(values) - 1)] if values else None


def load():
    if not os.path.exists(SAVED):
        return {}
    return {r["name"]: r for r in map(json.loads, open(SAVED, encoding="utf-8"))}


def save(rows):
    with open(SAVED, "w", encoding="utf-8") as f:
        for key in sorted(rows):
            f.write(json.dumps(rows[key], ensure_ascii=False, separators=(",", ":")) + "\n")
    meta = {"league": prices()[0]["league"], "fetched_utc": max(r["time"] for r in rows.values()),
            "source": "https://www.pathofexile.com/trade2, asking prices in exalted", "rows": len(rows)}
    with open(SAVED[:-1].replace(".json", ".meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=1)
        f.write("\n")


def show(rows):
    table, chaos = [], prices()[1]["chaos"]
    sets = json.load(open(CONFIG, encoding="utf-8"))["sets"]
    for r in rows:
        buy, sell = at(r.get("buy"), 1), at(r.get("sell"), 2)
        if not buy or not sell:
            continue
        cost = buy + r["cost"]
        chance = sets.get(r["name"].split(":")[0], {}).get("chance", 1)  # two-sided emotions hit about half the time
        table.append(((sell * 0.9 * chance - cost) / chaos, cost / chaos, sell / chaos, r))
    print(f"{'profit':>6} {'return':>6} {'cost':>5} {'sell':>5} {'listed':>6} {'age h':>6}  gone      craft   (chaos)")
    for profit, cost, sell, r in sorted(table, key=lambda t: -t[0] / t[1]):
        g = r.get("gone")
        gone = f"{g['gone']}/{g['of']} {g['minutes']}m" if g else "?"
        print(f"{profit:6.1f} {profit / cost:5.1f}x {cost:5.1f} {sell:5.1f} {r['sold']:6} {at(r['age'], 2):6}  {gone:9} {r['name']}")
    dead = [r["name"] for r in rows if not r.get("buy")]
    if dead:
        print("Finished item too cheap, base not priced: " + "; ".join(dead))


def links(name):
    """Two trade site links. The site keeps the whole search, gzipped, in the address."""
    cfg = json.load(open(CONFIG, encoding="utf-8"))
    pair, jewel, finisher = name.split(" | ")
    good = [cfg["stats"][g] for g in pair[pair.index(": ") + 2:].split(" + ")]
    add, side = cfg["finishers"][finisher][jewel]
    has = lambda i, kind="explicit": {"id": f"{kind}.stat_{i}"}
    count = lambda what, n: {"id": f"pseudo.pseudo_number_of_{what}_mods", "value": {"min": n}}
    both, add = [has(g) for g in good], cfg["stats"][add]
    buy = [{"type": "and", "filters": both + [count(side, 2)]},
           {"type": "not", "filters": [has(add), count("crafted", 1), count("fractured", 1)]}]
    sell = [{"type": "and", "filters": both},
            {"type": "count", "value": {"min": 1}, "filters": [has(add), has(add, "crafted")]}]
    for label, stats in (("buy", buy), ("sell", sell)):
        q = {"status": {"option": "securable"}, "type": jewel, "stats": stats, "filters": {
            "type_filters": {"filters": {"rarity": {"option": "rare"}}},
            "misc_filters": {"filters": {"corrupted": {"option": "false"}}}}}
        code = base64.urlsafe_b64encode(gzip.compress(json.dumps(q, separators=(",", ":")).encode(), mtime=0))
        league = prices()[0]["league"].replace(" ", "%20")
        print(f"{label}: https://www.pathofexile.com/trade2/search/poe2/{league}/{code.decode().rstrip('=')}")


def read(path):
    text = sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()
    if "~" in text:  # craftRows() lines: key~cost~sold~sell,..~age,..~bases~buy,..
        nums = lambda s: [float(v) if "." in v else int(v) for v in s.split(",") if v]
        rows = []
        for line in filter(lambda l: "~" in l, text.splitlines()):
            key, cost, sold, sell, age, bases, buy = line.strip().split("~")
            row = {"key": key, "cost": float(cost), "sold": int(sold), "sell": nums(sell), "age": nums(age)}
            rows.append({**row, "bases": int(bases), "buy": nums(buy)} if buy else row)
        return {"rows": rows}
    data = json.loads(text)
    return json.loads(data) if isinstance(data, str) else data


def main():
    cmd, args = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
    if cmd == "sets":
        for name, s in json.load(open(CONFIG, encoding="utf-8"))["sets"].items():
            print(f"{name}: {s['jewel']} + {s['finisher']}; {', '.join(s['good'])} ({s['why']})")
    elif cmd == "plan" and args:
        plan(args)
    elif cmd == "rank" and args:
        data, saved = read(args[0]), load()
        if data.get("stop"):
            print("The scan stopped early: " + data["stop"])
        now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        for r in data["rows"]:
            r["name"], r["time"] = r.pop("key"), now
            saved[r["name"]] = r
        save(saved)
        show(data["rows"])
    elif cmd == "gone" and args:
        saved = load()
        found = read(args[0])
        for key, g in found.items():
            saved[key]["gone"] = g
        save(saved)
        show([saved[k] for k in found])
    elif cmd == "links" and args:
        links(args[0])
    elif cmd == "list":
        show(load().values())
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
