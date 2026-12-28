#!/usr/bin/env python3
"""Overlay Craft of Exile's modifier weights onto our mod ids.

Game files only say whether a mod CAN roll (weight 1/0); real weights are server-side.
Craft of Exile publishes estimated weights. We match their tiers to our mods by
(mod group, affix type, required level, first stat range) and store the result in
data/mods/weights-coe.jsonl, clearly labelled as an estimate.

Usage: python3 -I scripts/coe_weights.py   (expects raw/coe/poec_data.json; fetch.py --coe downloads it)
"""
import json, re, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from common import read_jsonl, write_jsonl, write_json  # noqa: E402


def main():
    s = (ROOT / "raw/coe/poec_data.json").read_text(encoding="utf-8")
    d = json.loads(s[s.find("=") + 1:].rstrip().rstrip(";"))
    bases = {b["id_base"]: b["name_base"] for b in d["bases"]["seq"]}
    mods = read_jsonl(ROOT / "data/mods/mods.jsonl")
    norm = lambda t: re.sub(r"\s+", " ", re.sub(r"\(?[-+]?[0-9.]+(-[0-9.]+)?\)?", "#", t or "")).replace("+#", "#").strip().lower()  # noqa: E731
    mtext = {m["id"]: norm(m["text"]) for m in mods}
    idx = defaultdict(list)
    idx2 = defaultdict(list)
    idx3 = defaultdict(set)
    gid = {}
    for m in mods:
        if m["stats"]:
            st = m["stats"][0]
            idx3[(m["type"], m["required_level"], st.get("min"), st.get("max"), len(m["stats"]))].add(m["id"])
        gid[m["id"]] = tuple(m["groups"])
    for m in mods:
        for g in m["groups"]:
            idx2[(g, m["type"], m["required_level"])].append(m["id"])
    for m in mods:
        if not m["stats"]:
            continue
        rng = frozenset((x.get("min"), x.get("max")) for x in m["stats"])
        for g in m["groups"]:
            idx[(g, m["type"], m["required_level"], rng)].append(m["id"])
    rows, seen, total, matched = [], set(), 0, 0
    for cm in d["modifiers"]["seq"]:
        groups = (json.loads(cm["modgroups"]) if cm.get("modgroups") else None) or []  # CoE sends "null" for some mods
        for bid, tiers in (d["tiers"].get(cm["id_modifier"]) or {}).items():
            for t in tiers:
                total += 1
                try:
                    nv = json.loads(t["nvalues"])
                    first = nv[0] if nv else None
                    lo, hi = (first if isinstance(first, list) else [first, first])
                except Exception:  # noqa: BLE001
                    continue
                ids = []
                for g in groups:
                    rng = frozenset(tuple(v) if isinstance(v, list) else (v, v) for v in nv)
                    ids = idx.get((g, cm["affix"], int(t["ilvl"]), rng)) or []
                    if ids:
                        break
                if not ids:  # display scaling differs (e.g. per second vs per minute): accept a unique candidate
                    for g in groups:
                        c = idx2.get((g, cm["affix"], int(t["ilvl"]))) or []
                        if len(c) == 1:
                            ids = c; break
                if not ids:  # group names differ between sites: match on type, level and ranges if unambiguous
                    c = idx3.get((cm["affix"], int(t["ilvl"]), lo, hi, len(nv))) or set()
                    if c and len({gid[x] for x in c}) == 1:
                        ids = sorted(c)
                if not ids:
                    continue
                if len(ids) > 1:  # same group/level/range on several mods (armour%, evasion%, ES%): pick by text
                    want = norm(cm["name_modifier"])
                    ids = [x for x in ids if mtext.get(x) == want] or ids
                matched += 1
                key = (ids[0], bases.get(bid, bid))
                if key in seen:
                    continue
                seen.add(key)
                rows.append({"mod_id": ids[0], "coe_base": bases.get(bid, bid), "weight": int(t["weighting"]),
                             "coe_text": cm["name_modifier"]})
    rows.sort(key=lambda r: (r["coe_base"], r["mod_id"]))
    write_jsonl(ROOT / "data/mods/weights-coe.jsonl", rows)
    write_json(ROOT / "data/mods/weights-coe.meta.json", {
        "source": "https://www.craftofexile.com/?game=poe2 (json/poe2/main/poec_data.json)",
        "data_version_unix": 1781640702, "note": "Community-estimated weights. Use for odds, never as fact.",
        "tiers_total": total, "tiers_matched": matched, "rows": len(rows)})
    print(f"matched {matched}/{total} tiers, {len(rows)} rows")


if __name__ == "__main__":
    main()
