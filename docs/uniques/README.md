---
verified_patch: 0.5.5 (Path of Building unique list) + 1.0.0 notes
confidence: mods from Path of Building data; acquisition from poe2wiki (pre-1.0)
sources: data/uniques/uniques.jsonl, sources/wiki/unique-acquisition.txt
---
# Unique items

`data/uniques/uniques.jsonl`, one line per unique (435 in 0.5.5):

| Field | Meaning |
| --- | --- |
| `name`, `base`, `slot` | Name, base type, item slot |
| `implicits`, `explicits` | Current-version mod lines, ranges in brackets |
| `variants`, `older_variant_lines` | Older versions and the lines that only exist on them (old items keep old values unless a Divine Orb updates them) |
| `tags` | Mod tags plus derived tags (fire, minion, life ...) for searching |
| `acquisition` | `drop_restricted`, `drop_enabled`, `how` (boss, area, runeforging, quest), `source` |
| `in_game_data` | Name also present in the mined unique list |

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

Many new uniques (Duelist swords, Shadow daggers/traps and others) and many reworks: see section
"Unique Items" in `sources/patch-notes/1.0.0.md` (about 740 lines). New uniques are not in the 0.5 data. Some
existing uniques need a Divine Orb to receive new values.
