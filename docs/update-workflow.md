---
verified_patch: 1.0.0.2.4 tooling
confidence: tested on 0.5.5.10 and 1.0.0.2.4 (2026-12-12)
sources: scripts/
---
# Updating after a patch

1. Run `bash pob/setup.sh` first if Path of Building is not set up on this machine. update.sh uses it for the 8
   generated uniques and for `scripts/pob_modparse.py`, which records how PoB reads every stat line, so that
   `data/stats.jsonl` gets PoB's classification. Without PoB, stats fall back to stat-id words.
   `scripts/update.sh "<League Name>"` downloads all sources, rebuilds `data/` and `indexes/`, refreshes
   Craft of Exile weights and poe.ninja prices, and writes `changelog/<patch>.md` (diff against the last commit).
2. Save the patch notes: copy the official notes into `sources/patch-notes/<patch>.md` (poe2db mirrors them at
   `https://poe2db.tw/us/Version_<patch>`; the official forum blocks scripts).
3. `python3 -I scripts/stale_docs.py` lists docs verified against an older patch. Re-check each against the
   changelog and notes, edit, and bump its `verified_patch`.
4. Update `sources/wiki/unique-acquisition.txt` if the wiki has new drop sources (poe2wiki blocks scripts; use a
   browser and its Cargo API: table `items`, fields `name, drop_enabled, is_drop_restricted, drop_text`,
   where `rarity_id="unique"`).
5. Run `python3 -I scripts/check.py --base origin/main` and fix every ERROR. Its `links` lines and `COVER`
   lines come from `scripts/db.py`: compare the coverage with `docs/data-model.md`, and log a real drop (for
   example, fewer node lines mapped to stat ids after a text change) in `docs/known-gaps.md`. The SQLite
   database (`db/poe2.sqlite`) rebuilds itself on the next `db.py` call.
6. Commit with the patch number in the message.

## Source update timing

| Source | Usually updates |
| --- | --- |
| GGG tree export (`grindinggear/poe2-skilltree-export`) | shortly before or at a major patch |
| RePoE PoE2 export (`repoe-fork.github.io/poe2`) | days after a patch (shows the game version at the top) |
| Path of Building PoE2 data | days to weeks |
| Craft of Exile | after the community re-estimates weights |
| poe.ninja | live, once a league is indexed |

If RePoE lags, the GGG tree export can be used alone: `scripts/build.py` reads it from `raw/<patch>/ggg/`.

## Lessons from the 1.0 rebuild (2026-12-12)

- **RePoE stat translations can arrive empty.** 1.0.0.2.4 shipped every `English` list empty, which dropped
  tree and unique stat-id coverage to 0%. `scripts/fetch.py` (`translation_fallback`) now fills empty templates
  from the last good export (a fixed RePoE commit) and records it under `translation_fallback` in the manifest.
  Watch the `COVER` lines: a drop to near 0% means a source format broke, not the game.
- **New item classes.** 1.0 split Shield into TowerShield, CrestShield and Targe; `build.py` (`EQUIP`,
  `POOL_CLASSES`) and `odds.py` (`CLASS_FILE`, Craft of Exile names) list item classes by name. Compare the
  base counts per `item_class` in the changelog; `build.py` now deletes pool files of classes that are gone.
- **PoB lags the game.** `build.py` used PoB's gem list as the filter for real gems, which dropped every 1.0
  gem PoB does not know yet; gems the game lets you cut from uncut gems are now kept with `pob_listed: false`.
- PoB's `TreeData/1_0/` has `tree.lua` but no `tree.json`, so fetch logs `FAIL pob-src/tree.json`. Harmless:
  since 1.0 the class variants come from GGG's export.
