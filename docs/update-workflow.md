---
verified_patch: 0.5.5 tooling
confidence: tested on 0.5.5.10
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
