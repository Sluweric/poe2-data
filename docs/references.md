---
verified_patch: checked 2026-12-10 (before 1.0)
confidence: every URL and access method here was used to build this repo
sources: scripts/fetch.py, scripts/prices.py, scripts/coe_weights.py, pob/setup.sh
---
# References: where the data comes from and how to reach it

Use this when data is missing, looks wrong, or a patch lands. "Trust" says what each source is good for.

## Game data (machine-readable)

| Source | What | URL / access | Trust and quirks |
| --- | --- | --- | --- |
| GGG passive tree export | Official tree: nodes, stats, links, classes, ascendancies | `https://raw.githubusercontent.com/grindinggear/poe2-skilltree-export/main/data.json` | Official. Lags the patch by days. Lacks class-specific node variants (use PoB's tree) |
| RePoE PoE2 (repoe-fork) | Mined game files: gems, skills, mods, bases, uniques, stat translations, keywords | `https://repoe-fork.github.io/poe2/` (`<file>.json`; version on the index page) | Game files, so exact text. Mod spawn weights are only 0/1; real weights are server-side |
| PoB data export | PoB's own data as JSON: gems (obtainable list), uniques with mod text, essences, runes, mod tables | `https://repoe-fork.github.io/pob-data/poe2/` | Curated by PoB; best source for unique mod text. Its `Uniques/Special/Generated.json` is empty (see PoB below) |
| Path of Building PoE2 source | Calculation code (CalcOffence/CalcDefence/CalcPerform, ModParser), tree with class variants, generated uniques | `https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2` (dev branch); raw files via `https://raw.githubusercontent.com/PathOfBuildingCommunity/PathOfBuilding-PoE2/dev/src/` | Community model of the mechanics, very well maintained. Tree version list in `src/GameVersions.lua`. Run it headless: `docs/pob.md` |
| Craft of Exile 2 | Estimated mod weights per base, mod groups, tiers | `https://www.craftofexile.com/json/poe2/main/poec_data.json?v=<n>` (file starts with `poecd=`; the page source gives the current `v`) | Community estimates from drop samples. Good for odds, not exact. Data dated 2026-06-16 at fetch time |
| poe.ninja PoE2 | Prices (exchange: currency, fragments, essences, runes, omens ...) | `https://poe.ninja/poe2/api/economy/exchange/current/overview?league=<League>&type=<Type>` | Market snapshot; thin markets swing. Unique item prices need the trade site |

## Text sources (read by a person or an agent)

| Source | What | Access | Quirks |
| --- | --- | --- | --- |
| Official patch notes | Every change per patch | Forum: `https://www.pathofexile.com/forum/view-thread/4023062` (1.0.0). Mirror: `https://poe2db.tw/us/Version_<patch>` (e.g. `Version_1.0.0`) | The forum and pathofexile2.com are blocked or JS-only for cloud sessions; poe2db's mirror is plain HTML. Saved copy: `sources/patch-notes/` |
| poe2wiki | Mechanics pages, unique acquisition, item and mod tables, skill "functions and interactions" notes (`sources/wiki/interactions.jsonl`, refresh steps in `docs/synergy.md`) | `https://www.poe2wiki.net/w/api.php` (MediaWiki API: `action=parse`, and `action=cargoquery` for tables such as `items`) | Cloudflare blocks cloud sessions: open any wiki page in the built-in browser, then call `fetch('/w/api.php?...')` from that page. Cargo limit 500 rows per call (use `offset`). License CC BY-NC-SA 3.0 |
| poe2db.tw | Item lists, mod tables, unique pages, patch-note mirror | `https://poe2db.tw/us/<Page>` (e.g. `Unique_item`, `Version_1.0.0`) | Reachable directly. Often shows new-patch items first. Page markup changes; parse loosely |

| Build guides (Mobalytics) | Guide trees per stage, gems, gear: benchmarks for our own trees | Browser only (proxy blocks mobalytics.gg; WebFetch sees no tree). In the page: `window.__PRELOADED_STATE__`, the object with `buildVariants.values`; each variant's `passiveTree.mainTree/set1Tree/set2Tree/ascendancyTree.selectedSlugs` are `node-<GGG id>`, `attributeNodes` the attribute picks. Variant titles: `childrenVariants` of the "Build Variants" widget. `fetch()` of the guide URL from inside the page returns all variants | Empty variants mean the author left that stage blank. Guides change daily: note the date read |

Useful Cargo query (unique list with drop flags):
`/w/api.php?action=cargoquery&format=json&tables=items&fields=items.name,items.class,items.base_item,items.drop_enabled,items.is_drop_restricted,items.drop_text&where=items.rarity_id="unique"&limit=500&offset=0`

## Access summary for cloud sessions

- Allowed in the environment's network settings: repoe-fork.github.io, raw.githubusercontent.com, github.com,
  poe2db.tw, poe.ninja, www.craftofexile.com, www.poe2wiki.net, pathofexile2.com, www.pathofexile.com.
- Cloudflare-blocked from the container even when allowed: poe2wiki, pathofexile.com forum and trade site. Use
  Claude in Chrome (Eric's default since 2026-12-10), or the built-in browser if Chrome is not connected. Both need
  Eric's computer online, so the scheduled routine cannot rely on them.
- Path of Building: `bash pob/setup.sh` (about a minute) gives a fresh dev copy; a local Windows copy is not needed.

## Where each source is used

| Data | Built from |
| --- | --- |
| `data/tree/` | GGG export + PoB tree (`class_variants`) |
| `data/skills/` | RePoE (gems, skills, tags) filtered by PoB `Gems.json` |
| `data/mods/`, `data/items/` | RePoE; essences and runes from PoB; `weights-coe.jsonl` from Craft of Exile |
| `data/uniques/` | PoB uniques + PoB generated uniques + wiki (acquisition, stubs) + patch notes (`patch_changes`, `renamed`) |
| `data/market/` | poe.ninja |
| `data/keywords.jsonl` | RePoE keywords (the in-game glossary) |

Every fetched file and its SHA-256 is listed in `sources/manifest-<label>.json`.
