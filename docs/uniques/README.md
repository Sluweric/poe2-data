---
verified_patch: 0.5.5 (Path of Building unique list) + 1.0.0 notes, hotfixes 1-9, 1.0.0b and the 1.0.0b hotfix
confidence: mods from Path of Building data; acquisition from poe2wiki (pre-1.0)
sources: data/uniques/uniques.jsonl, sources/wiki/unique-acquisition.txt, sources/wiki/uniques-not-in-pob.txt,
  indexes/uniques-changes-1.0.0.json
---
# Unique items

`data/uniques/uniques.jsonl`, one line per unique: 485 records. 443 have full mods (Path of Building 0.5.5,
including 8 jewels/rings PoB generates at runtime such as Megalomaniac); 42 are name-only stubs
(`mods_known: false`) for uniques only the wiki has (1.0 additions, renames, tablets, relics).

| Field | Meaning |
| --- | --- |
| `name`, `base`, `slot` | Name, base type, item slot |
| `implicits`, `explicits` | Current-version mod lines, ranges in brackets |
| `variants`, `older_variant_lines` | Older versions and the lines that only exist on them (old items keep old values unless a Divine Orb updates them) |
| `tags` | Mod tags plus derived tags (fire, minion, life ...) for searching |
| `acquisition` | `drop_restricted`, `drop_enabled`, `how` (boss, area, runeforging, quest), `source` |
| `in_game_data` | Name also present in the mined unique list |
| `mods_known`, `stub_note` | `false` on stubs; the note says why (1.0-new, 1.0-rename, non-gear, pob-missing) |
| `patch_changes` | `{"1.0.0": {"change": "new/reworked/rebalanced", "line": N}}`: the mods here are outdated, read that line of `sources/patch-notes/1.0.0.md` |
| `renamed` | New name in a patch (e.g. Infernoclasp becomes Molten Tenet in 1.0) |

## Completeness check (2026-12-10)

| Source | Uniques | Result |
| --- | --- | --- |
| Path of Building data (mods) | 433 names + 8 generated | Base of this file |
| RePoE `uniques.json` (game files) | 441 names | All 441 present. The 8 PoB lacked were the runtime-generated ones, now added |
| poe2db.tw Unique_item | 447 names | Differences: 15 tablets (non-gear), 2 new 1.0 items already shown (Kaom's Roots, Siegebreaker), 8 drop-disabled legacy items it hides |
| poe2wiki Cargo `items` | 479 names | 42 not in PoB: 16 new in 1.0, 4 renamed in 1.0, 6 pre-1.0 uniques missing from PoB and RePoE, 16 tablets/relics. Added as stubs |

`indexes/uniques-changes-1.0.0.json` lists every unique the 1.0 notes call new (69 without data), reworked or
rebalanced (126 in this file), with the line number in the notes. Before using a unique's mods, check
`patch_changes`.

Since the 1.0.1.2.2 rebuild (2026-12-28) Path of Building ships 1.0 uniques: 521 records, 23 of them name-only. Counts
and "0.5 data" remarks elsewhere on this page describe the state before that.

## How uniques are obtained

1. **World drops** (`drop_restricted: false`): any area at or above the base's drop level. These can also be
   made with an Orb of Chance on the matching normal base (random among that base's uniques), or with
   Omen of the Ancients (any unique of that item class).
2. **Restricted drops** (`drop_restricted: true`, 87 entries): bosses (Arbiter of Ash, Xesht, Trialmaster,
   Zarokh, Atziri ...), Simulacrum, Trial rewards, Runeforging Starlit Ore, quests. `how` says where.
   Blank sources are marked "not documented on the wiki yet".
3. **Disabled** (`drop_enabled: false`): currently not obtainable (legacy or removed).
4. **Corrupted transformations**: Vaal Cultivation Orb, corrupting Guiding Palms into Palm of the Dreamer.

Price check with the trade site or poe.ninja before farming a restricted unique (see ../trading/README.md).

## 1.0

Path of Building and RePoE still have 0.5 data; poe2db and the wiki have started adding 1.0 items. Many new uniques (Duelist swords, Shadow daggers/traps and others) and many reworks: see section
"Unique Items" in `sources/patch-notes/1.0.0.md` (about 740 lines). New uniques are not in the 0.5 data. Some
existing uniques need a Divine Orb to receive new values.

Addendum fetched 2026-12-11 (section "Updates for 11/12/26 (NZT)" at the end of the notes): Original Sin now has
"Chaos Resistance of Enemies in your Presence is 0" (existing items unaffected); Sunsplinter now grants
+2/+1/+1 to Fire/Cold/Lightning skills at random (was +3/+2/+1). Both are in `patch_changes`; so are Ako's Answer and
Fairgraves' Curse, which the build missed before 2026-12-11 because GGG marked their lines "(NEW)".

Hotfixes (summaries in `sources/patch-notes/1.0.0-hotfix-*.md`, not in `patch_changes`):
- Hotfix 4 (2026-12-12): Fairgraves' Curse's Spectral Fire could Ignite; fixed.
- Hotfix 5 (2026-12-12): Igniferis temporarily back to the pre-1.0 regeneration rule (1 Life for every 0.2 Life
  Recovery per second, every 4 seconds) instead of the 1.0 notes' 4 Life for every 0.5; GGG says both values will
  be corrected later. Read from mirrors, verify against the official post.
- Hotfix 8 (2026-12-13): fixed an instance crash when equipping Pale Sovereign's Demand (Unique Diamond). No stat change.
- 1.0.0b (2026-12-14, `sources/patch-notes/1.0.0b.md`, GGG's text via poe2db): Atsak's Sight (helmet) no longer
  grants an unintended Skill; GGG will change its "Critical Hits Poison the enemy" line to "Ambushing Hits Poison the
  enemy" in a future patch (not yet done). New 1.0 skills and Rhoa Mount can now roll on Prism of Belief (the
  1.0.0.4 rebuild's variant list, from Path of Building 0.26.0, changed with it).
- 1.0.0b Hotfix (2026-12-15, `sources/patch-notes/1.0.0b-hotfix-1.md`, mirror text): **The Mutable Star** (body armour)
  granted a larger bonus to effective armour than intended; fixed (a nerf; GGG gave no number). Client crash with
  Conduit of the Stormy Seas fixed.
