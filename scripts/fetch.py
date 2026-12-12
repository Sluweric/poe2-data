#!/usr/bin/env python3
"""Download raw source data into raw/<label>/ and write a manifest.

Usage: python3 -I scripts/fetch.py [label]
label defaults to the RePoE PoE2 game version (e.g. 0.5.5.10).
raw/ is gitignored; the manifest (hashes, sizes, urls) is copied to sources/.
"""
import hashlib, json, os, re, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPOE = "https://repoe-fork.github.io/poe2/"
POB = "https://repoe-fork.github.io/pob-data/poe2/"
GGG_TREE = "https://raw.githubusercontent.com/grindinggear/poe2-skilltree-export/main/data.json"
POB_SRC = "https://raw.githubusercontent.com/PathOfBuildingCommunity/PathOfBuilding-PoE2/dev/src/"

REPOE_FILES = """skill_gems skills gem_tags base_items mods mods_by_base uniques item_classes tags
keywords ascendancies characters augments active_skill_types tag_details buffs cost_types""".split()
REPOE_TRANSLATIONS = """stat_descriptions passive_skill_stat_descriptions gem_stat_descriptions
skill_stat_descriptions meta_gem_stat_descriptions""".split()
POB_FILES = """Gems CurrencyNames Essence ModRunes ModItem ModItemExclusive ModCorrupted ModJewel
ModFlask ModCharm SkillStatMap TradeSiteStats Misc Costs""".split()
# RePoE's 1.0.0.2.4 export (2026-12-12) has every stat translation with an empty "English" list. Until it is
# fixed, English templates come from the last export that had them (0.5.5.10), matched by stat ids.
TRANSLATION_FALLBACK = ("https://raw.githubusercontent.com/repoe-fork/poe2/"
                        "c7cad94d644b4564ba3102436f250de3f63874bc/data/stat_translations/")
POB_UNIQUES = """amulet axe belt body boots bow claw crossbow dagger fishing flail flask focus gloves helmet
incursionlimb jewel mace quiver ring sceptre shield soulcore spear staff sword talisman tincture traptool wand""".split()
POB_UNIQUES_SPECIAL = "Generated New WatchersEye race".split()
POB_LUA = ["Modules/CalcTools.lua", "Modules/CalcOffence.lua", "Modules/CalcDefence.lua",
           "Modules/CalcPerform.lua", "Modules/ModParser.lua", "Data/Global.lua",
           "Data/Skills/act_int.lua"]  # act_int: gem level requirement table


def get(url, retries=3):
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "poe2-data-fetch/1.0"})
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            if i == retries - 1:
                raise
            time.sleep(3 * (i + 1))


def translation_fallback(out, manifest):
    """Fill empty English templates from TRANSLATION_FALLBACK (same stat ids); record it in the manifest."""
    for f in REPOE_TRANSLATIONS:
        p = out / "repoe" / "stat_translations" / f"{f}.json"
        if not p.exists():
            continue
        cur = json.loads(p.read_text(encoding="utf-8"))
        if any(t.get("English") for t in cur):
            continue
        url = TRANSLATION_FALLBACK + f + ".json"
        try:
            old = json.loads(get(url))
        except Exception as e:  # noqa: BLE001
            print(f"FAIL fallback {f}: {e}")
            continue
        eng = {tuple(t["ids"]): t["English"] for t in old if t.get("English")}
        filled = 0
        for t in cur:
            e = eng.pop(tuple(t["ids"]), None)
            if e:
                t["English"] = e
                filled += 1
        # stats the old export translated but the new one no longer lists: kept so older text still matches
        appended = [{"ids": list(k), "English": v} for k, v in sorted(eng.items())]
        cur += appended
        p.write_text(json.dumps(cur, ensure_ascii=False), encoding="utf-8")
        missing = sum(1 for t in cur if not t.get("English"))
        manifest.setdefault("translation_fallback", []).append(
            {"file": f, "english_from": url, "filled": filled, "appended": len(appended), "still_missing": missing})
        print(f"WARN {f}: no English in this export; {filled} filled and {len(appended)} added from 0.5.5.10, "
              f"{missing} stats still without English")


def repoe_version():
    html = get(REPOE).decode("utf-8", "replace")
    m = re.search(r"version\s+([0-9][0-9.]*)", html)
    return m.group(1) if m else "unknown"


def main():
    version = repoe_version()
    label = sys.argv[1] if len(sys.argv) > 1 else version
    out = ROOT / "raw" / label
    jobs = []
    jobs += [(REPOE + f + ".json", f"repoe/{f}.json") for f in REPOE_FILES]
    jobs += [(REPOE + f"stat_translations/{f}.json", f"repoe/stat_translations/{f}.json") for f in REPOE_TRANSLATIONS]
    jobs += [(POB + f + ".json", f"pob/{f}.json") for f in POB_FILES]
    jobs += [(POB + f"Uniques/{f}.json", f"pob/Uniques/{f}.json") for f in POB_UNIQUES]
    jobs += [(POB + f"Uniques/Special/{f}.json", f"pob/Uniques/Special/{f}.json") for f in POB_UNIQUES_SPECIAL]
    jobs += [(GGG_TREE, "ggg/data.json")]
    jobs += [(POB_SRC + f, "pob-src/" + f) for f in POB_LUA]
    # PoB's own tree (latest version): has class-specific node variants ("options") the GGG export lacks.
    tv = re.search(r'treeVersionList = \{([^}]*)\}', get(POB_SRC + "GameVersions.lua").decode())
    pob_tree = re.findall(r'"([0-9_]+)"', tv.group(1))[-1] if tv else "0_5"
    jobs += [(POB_SRC + f"TreeData/{pob_tree}/tree.json", "pob-src/tree.json")]
    manifest = {"label": label, "repoe_game_version": version, "pob_tree_version": pob_tree,
                "fetched_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "files": []}
    for url, rel in jobs:
        dest = out / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        try:
            data = get(url)
        except Exception as e:  # noqa: BLE001
            print(f"FAIL {rel}: {e}")
            manifest["files"].append({"path": rel, "url": url, "error": str(e)})
            continue
        dest.write_bytes(data)
        manifest["files"].append({"path": rel, "url": url, "bytes": len(data),
                                  "sha256": hashlib.sha256(data).hexdigest()})
        print(f"ok   {rel} {len(data)}")
    translation_fallback(out, manifest)
    # Craft of Exile (weights estimate): resolve the versioned data URL from its page
    try:
        page = get("https://www.craftofexile.com/?game=poe2").decode("utf-8", "replace")
        m = re.search(r"json/poe2/main/poec_data\.json\?v=\d+", page)
        if m:
            data = get("https://www.craftofexile.com/" + m.group(0))
            (ROOT / "raw" / "coe").mkdir(parents=True, exist_ok=True)
            (ROOT / "raw" / "coe" / "poec_data.json").write_bytes(data)
            manifest["files"].append({"path": "../coe/poec_data.json", "url": "https://www.craftofexile.com/" + m.group(0),
                                      "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()})
            print("ok   coe", len(data))
    except Exception as e:  # noqa: BLE001
        print("FAIL coe", e)
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1))
    (ROOT / "sources").mkdir(exist_ok=True)
    (ROOT / "sources" / f"manifest-{label}.json").write_text(json.dumps(manifest, indent=1))
    print("label", label)


if __name__ == "__main__":
    main()
