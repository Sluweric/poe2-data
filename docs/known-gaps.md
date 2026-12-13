---
verified_patch: 1.0.0.2.4 data (uniques 0.5) + 1.0.0 notes and hotfixes
confidence: list of known unknowns; update whenever one is found or fixed
sources: build review on 2026-12-10
---
# Known gaps and open questions

| Area | Gap | Workaround |
| --- | --- | --- |
| All data | Rebuilt 2026-12-12 from RePoE 1.0.0.2.4 (gems, mods, bases, currency, socketables) and the GGG 1.0 tree. Uniques still come from Path of Building's 0.5 data | Patch notes override uniques; rebuild when PoB ships 1.0 uniques |
| Stat text templates | RePoE's 1.0.0.2.4 export has every stat translation with an empty English list (upstream bug, seen 2026-12-12). `scripts/fetch.py` fills them from the 0.5.5.10 export by stat id; about 900 stats new in 1.0 have no template, so lines using them get no stat id | Drop the fallback when RePoE ships English again (`manifest-*.json` `translation_fallback`) |
| Gems missing from PoB | PoB's gem list (pob-data mirror) is still 0.5, so 57 actives and ~80 supports (Duelist, Shadow, new 1.0 supports) are kept from the game data only: `pob_listed: false`, no `tier`, `family` or `max_level` | Rebuild when PoB's gem data has 1.0 |
| 1.0 numbers vs notes | Galvanic Rounds: notes say 30-190% Attack Damage at gem levels 1-20; the 1.0 game data says 30% at 1 and 109% at 20 (190% is near level 29). Data is from the live client, so probably right | Eric to decide; check the gem tooltip in game |
| Duelist, Shadow | Skills and bases are in the data since the 1.0 rebuild (2026-12-12); new uniques are not (PoB 0.5 uniques). Ascendancy node text since the 1.0 tree export (2026-12-11) | `docs/classes/README.md`; patch notes sections "New Class" |
| Master-at-Arms | Press release (2026-11-12): arrives "at a later date". 1.0 patch notes (2026-12-08): listed as a new ascendancy, no details | Check the ascendancy altar at launch (row 10 below) |
| Ascendancy nodes | Resolved 2026-12-11: the 1.0 tree export has the new and renamed nodes; removed ones are gone. Skills granted by new nodes are in the gem data since 2026-12-12 when the game lists them as gems | `docs/classes/README.md`; rebuild when RePoE has 1.0 |
| Mod weights | Real weights are server-side. Craft of Exile estimates (data dated 2026-06-16) cover most single and hybrid mods on gear; a few tiers per base still lack a weight | `odds.py` lists unknown-weight tiers separately |
| Passive points | 0.5 total 123 (99 levels + 24 quests); 1.0 quest total unknown after Interludes removal | Verify in game |
| Gem rules | Resolved from the game glossary: only Lineage supports (and global persistent-skill supports) are limited to one skill | |
| Conversion scaling | Resolved: converted/gained damage scales only with final-type mods (glossary + PoB) | |
| Defence formulas | 0.5 formulas from PoB; 1.0 notes do not mention formula changes | Recheck when PoB ships 1.0 |
| League material | Partly resolved 2026-12-12: the 1.0 game data names the Conquerors reforging currencies (`data/items/currency.jsonl`, ids `ConquerorsReforge*`): Forgemark tiers (Crimson Iron / Scarlet Hide / Vermilion Gold, then Sanguine Iron, Incurable Hide, Auric Gold, Raw Bloodstone, then Sovereign Iron / Undying Hide / Eternal Gold), Upgrading Forgemarks (Crimson Copper / Leather / Silver) and Bloodmarks (Bloodvial of Eldra / Komaki / Rithva / Sevira, suffix only). What a Forgemark rolls is not in the data | Read a guide or the wiki after launch week |
| Unique mods | 42 uniques are name-only stubs (1.0-new, renamed, tablets, relics, 6 missing from PoB/RePoE); 126 have outdated mods per the 1.0 notes (`patch_changes`) | Read the patch-note line; rebuild after PoB updates |
| Unique acquisition | Pre-1.0 wiki data; 38 restricted uniques have no documented source | Ask the user / check wiki after launch |
| Currency list | Game files include PoE1 leftovers; `traded_on_ninja` flags what is actually traded | Prefer items with the flag |
| Tree class variants | Since 1.0 from GGG's own export (`overridePairs`, 156 nodes). PoB's 0.5 tree also had 13 Abyssal Lich variants the 1.0 export does not list; PoB's 1_0 tree file did not exist yet on 2026-12-11 | Check an Abyssal Lich node in game |
| Path of Building | PoB has the 1.0 tree (1_0) since 2026-12-11; release 0.25.0 (2026-12-11, "1.0 Updates") still has 0.5 game data (no 1.0 uniques or supports, quest rewards with Interludes). Default config assumes a pinnacle boss | See `docs/pob.md`; trust the game over PoB |
| Minion and utility gem numbers | 32 active gems (minions, banners, Parry, Time Freeze, ...) have no per-level damage in `gem_levels.jsonl`: minion damage lives in monster data, not in the export | Path of Building (`scripts/pob.py`) |
| Stat classification | 46% of stats are classified by Path of Building's parser; the rest (map, monster, utility stats) from stat-id words, so some are misfiled; `db.py scales` is a rough list | Confirm with `scripts/pob.py weights` |
| Lines PoB ignores | About 14% of tree node and unique lines are not read by PoB's ModParser (`pob_unread`), so PoB DPS/defence numbers leave them out | `unique_lines.pob_reads = 0`; check those lines by hand |
| Unmapped unique lines | About 3.5% of unique lines match no game text template (PoB wording, jewel radius variants); they have no stat ids | `scripts/db.py links` lists coverage; read the line text |
| Passive attribute stat ids | The tree export has text only; "+5 to Strength" maps to `additional_strength` (the id item mods use). Passives may use `base_strength` in game files; both are flat Strength | None needed for planning |
| Unique bases | 5 uniques (PoB 0.5 data) name bases the 1.0 game data does not have: Alpha's Howl (Armoured Cap), Collapsing Horizon (Wyrm Quarterstaff), Hyrri's Ire (Armoured Vest), Thunderstep (Steeltoe Boots), Vis Mortis (Plated Raiment) | Rebuild after PoB ships 1.0 uniques |
| Masteries | Tree export has mastery nodes without stats (435 in 1.0) | Treated as non-allocatable |
| Atlas passive tree | No machine-readable Atlas tree (not in GGG's export or RePoE); 1.0 rebuilds the core tree | In-game tree; `docs/endgame/README.md` |
| Map revives | poe2wiki disagrees with itself: Atlas page says 5 revives with 0-1 waystone mods, Waystone page says 6 with none | Check in game (row 8 below) |
| Fate fragments | Cowardly / Deadly / Victorious Fate and Call of the Shadows: what they open is not documented in the sources used | Ask Eric or check the wiki after launch |
| Meta builds | poe.ninja builds data is internal; `docs/meta/README.md` is read by hand in the built-in browser | Skipped when Eric's computer is offline |
| Rare item prices | Trade site blocks cloud sessions (curl) | Use Claude in Chrome (no bot check on 2026-12-10); the built-in browser got the Cloudflare check again later that day. Needs Eric's computer online: `scripts/trade.js` in `docs/trading/README.md` |
| Standard prices | Not refreshed since 2026-12-11 (Eric does not play Standard). poe.ninja indexes Standard exchange items since the evening of 2026-12-10 (`ninja-standard.jsonl`), but not Standard uniques or builds. Divine rate conflict on 2026-12-10: poe.ninja 1,197 exalted per divine, trade-site listings 120-300 exalted (both thin markets) | Uniques and rares: official trade API (`/api/trade2/search/poe2/Standard`) in Claude in Chrome; no login needed. Check `tradeRate` before trading currency on Standard |
| PoB: Hollow Form | PoB has no special model for Hollow Form: DPS is one image stream, image count and power-charge images are not counted, and attack speed changes nothing for Whirling Assault under it | Use PoB for relative comparisons of hit damage only; verify speed effects in game |
| PoB default config | Default config leaves charges, "crit recently", full life and dazed off; for charge/crit builds DPS is about half of real | Set them with `scripts/pob.py --config` (or in the build) before ranking nodes |
| PoB: weapon set 2 | PoB calculates with weapon set 1 active: weapon set 2 passives read 0, and buffs from skills used in weapon set 2 (e.g. Rend's damage gained as Lightning) are not applied to the main skill | Ask what each weapon set is for; never call weapon set 2 nodes useless from PoB alone (`docs/pob.md`) |
| Synergy links | `data/synergy/links.jsonl` roles are derived from stat id words, PoB's reading and skill text; some roles are wrong, and some lines no rule explains (433 in the queue on 2026-12-11). Built from 1.0 ascendancy nodes since 2026-12-11; mechanic `infernal_flame` now matches nothing (its 0.5 nodes were reworked) | Quote the exact line before recommending; `synergy.py queue`; curate after the 1.0 export (`docs/synergy.md`) |
| Armour Explosion 1.0 values | Patch notes conflict: "Support Gem Changes" says 75-365% Attack Damage at levels 1-20; GGG's addendum ("Updates for 11/12/26 (NZT)", fetched 2026-12-11) says 40-145% | Addendum is later, so docs use 40-145%; confirm in game or the 1.0 export |
| PoB: Spirit over-reservation | PoB lets reservations exceed Spirit (test character: 150 of 100) and still applies every buff | Check `pob.py value` spirit lines and ask which buffs really run |
| PoB export: dropped gems and quest rewards | A real character's PoB code (from PoB's import or poe.ninja's "Import code", checked 2026-12-13) left out Elemental Penetration on both skills, although poe.ninja's own skill list and the game show it. Likely cause: PoB's `Data/Gems.lua` has four entries under the same key `SkillGemElementalPenetrationSupport` (old Cold/Fire/Lightning Penetration ids plus the new one), so only one survives. The same export has every campaign quest reward off, so Spirit reads 1 and fire, cold and lightning resistance read 10% low each | Compare the gem list with poe.ninja's Skills section or ask Eric; add missing supports by hand. Set the `quest...` Config inputs to true before reading Spirit and resistances |

## Verify after the 1.0 release (check daily until each is closed)

Each item closes only with confirmation from a source (game, official notes, PoB 1.0, or the wiki citing the game).
Record the answer and the source here, then fix the doc it belongs to.

| # | Check | How | Fix in |
| --- | --- | --- | --- |
| 1 | Total passive points in 1.0 (quest rewards after the Interludes were removed) | PoB 1.0 `Data/QuestRewards.lua`, or poe2wiki "Passive skill" page after launch. 2026-12-11: PoB 0.25.0 still has the 0.5 list (Interludes, 12 rewards of 2), so not usable yet | `docs/mechanics/README.md` "Passive points", `docs/tree/README.md` |
| 2 | Armour, evasion, deflect, ES formulas unchanged in 1.0 | `scripts/pob_check.py` exit 20, then compare `CalcDefence.lua` and `Data.lua` constants with the 0.5 values in the mechanics doc. 2026-12-11: PoB 0.24.0 to 0.25.0 changed no armour, evasion, deflect or ES formula code or constants (only leech and ES recharge plumbing), but PoB's game constants are still 0.5 data; keep open until PoB loads 1.0 data or the game confirms | `docs/mechanics/README.md` "Formulas" |
| 3 | Glossary values that 1.0 changed (exposure -30%, ailment durations, Critical Weakness). **Closed 2026-12-12**: the 1.0 glossary (`data/keywords.jsonl`, RePoE 1.0.0.2.4) matches the mechanics 1.0 table: Exposure -30%, Ignite 5 s, Poison 4 s, Bleeding 30% and 8 s on monsters, Armour Break 15 s, Critical Weakness +1% per stack up to 10, Arcane Surge 8 s | `data/keywords.jsonl` | `docs/mechanics/README.md` 1.0 table |
| 4 | 1.0 unique mods (69 new without data, 126 changed) | PoB 1.0 data, then rebuild. 2026-12-11: PoB 0.25.0 has no 1.0 uniques yet (Ako's Answer missing) | `data/uniques/` via rebuild |
| 5 | Class-specific tree nodes still match. **Closed 2026-12-11**: GGG's 1.0 tree export carries them itself (`overridePairs`, 156 nodes); only 13 Abyssal Lich variants from PoB 0.5 are missing (Known gaps, "Tree class variants") | GGG 1.0 tree export | `docs/tree/README.md` (done) |
| 6 | Character import of items and skills | First real API response through `scripts/pob.py import` | `docs/pob.md` |
| 7 | Pinnacle bosses: 3 Atlas points (1.0 notes say "previously 6"; the pre-1.0 wiki already says 3) | In game, or the wiki after launch | `docs/endgame/README.md` "Atlas passive trees" |
| 8 | Map revives with an unmodded waystone (wiki: 5 or 6) and the 1.0 core Atlas tree (75 points) | In game | `docs/endgame/README.md` |
| 9 | Unique price types on poe.ninja for the 1.0 league (`scripts/prices.py` uniques file not empty). **Closed 2026-12-12**: `ninja-conquerors-of-wraeclast-uniques.jsonl` has 190 rows (exchange file 284) | First `prices.py` run after poe.ninja indexes the league | `docs/trading/README.md` |
| 10 | Master-at-Arms playable at launch; which acts give the trial quests now the Interludes are gone. (Duelist 11/11/7 and Shadow 7/11/11 base attributes confirmed by the 1.0 game data, `characters.json`, 2026-12-12) | In game, or the 1.0 tree export | `docs/classes/README.md` |
| 11 | Synergy catalogue on 1.0 data, MVP pace (Eric, 2026-12-10: part of these checkups, no separate project). After each rebuild: `synergy.py build`, read the new `queue` lines; each day, curate a few combos (ascendancy notables first) into `sources/synergy/curated.jsonl` with a source, and re-check existing entries against new notes | `docs/synergy.md`; 1.0 notes, game text, wiki, build write-ups | `sources/synergy/curated.jsonl`, `sources/synergy/mechanics.json` |

Decided (Eric, 2026-12-10): enemy defences stay generic, as Path of Building's default pinnacle boss (level 82,
50% elemental resistance, 0% chaos). This is the neutral target for comparing builds; no per-boss data is planned.
