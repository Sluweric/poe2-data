---
verified_patch: 0.5 endgame (poe2wiki, page revision 2026-10-05) + 1.0.0 patch notes
confidence: structure from the wiki, item names from data; 1.0 reworks the core Atlas tree, so point counts and tree advice are unverified until launch
sources: https://www.poe2wiki.net/wiki/Atlas, https://www.poe2wiki.net/wiki/Atlas_passive_tree, https://www.poe2wiki.net/wiki/Waystone, https://www.poe2wiki.net/wiki/Precursor_tablet, https://www.poe2wiki.net/wiki/Pinnacle_boss, sources/patch-notes/1.0.0.md "Endgame Changes" and "Conquerors of Wraeclast League", data/items/currency.jsonl, data/mods/pools/Waystones.json, data/mods/pools/Tablet.json
---
# Endgame: the Atlas, maps, bosses and Atlas passives

Read this before planning a mapping strategy, a farm or a pinnacle boss attempt. Farming strategies people
currently run are in `docs/farming/README.md`; prices in `docs/trading/README.md`.

## How maps work

- **The Atlas** is an endless personal world map (not shared with party members). You start at the Ziggurat
  Refuge and open maps next to ones you have completed, using a **Waystone** in the Map Device.
- **Waystone tier (1-16) sets the area level** (the wiki gives Tier 15 = area level 79, Tier 16 = 80). Tier 16
  mostly comes from corrupting a Tier 15. Three waystones of the same tier and rarity at the Reforging Bench give
  one of the next tier.
- **Waystone mods** (up to 3 prefixes and 3 suffixes) make the map harder and more rewarding. Mod pool:
  `data/mods/pools/Waystones.json` (5 pools by tier band). More explicit mods means **fewer revives**: down to
  0 revives with 6 or more. Sources disagree on the count with no mods (Atlas page: 5, Waystone page: 6; see
  `docs/known-gaps.md`).
- **Completing a map** = killing its boss (some maps have another objective). Dying to the map boss despawns
  the rest of the map's content. A failed map can be re-entered but has no extra content, no tablets and 50%
  less experience.
- **Tablets** (`Precursor tablets`) go in the Map Device next to the waystone and add an encounter or modifiers.
  How many fit depends on the waystone's explicit mod count: 1 tablet with 1-2 mods, 2 with 3-5, 3 with 6+.
  Each empty slot adds a chance for other tablet-able encounters to spawn on their own. 8 bases in
  `data/mods/pools/Tablet.json`: Breach, Expedition, Delirium, Ritual, Abyss, Temple, Irradiated (generic
  modifiers) and Overseer (map boss) Tablet. Tablets have limited uses. Corrupt them with Ancient Infuser,
  not Vaal Orb.

## Map encounters and their pinnacle bosses

Each major encounter has a hub on the Atlas, a questline, its own small Atlas passive tree, and a pinnacle boss
opened by a key item. Key names are from `data/items/currency.jsonl`; first kills use a quest version of the
key with unlimited revives, repeat kills use the tradable key (2 revives, higher monster level).

| Encounter | Hub (direction from the start) | Path to the pinnacle | Pinnacle boss | Key item(s) |
| --- | --- | --- | --- | --- |
| Precursor Fortress | Ancient Gateway (north) | Two Enigma Chamber keys, then The Burning Monolith | The Arbiter of Ash | Ancient / Faded / Weathered Crisis Fragment for repeat fights (from the three city Citadels) |
| Origin Tower (inside the Fortress) | behind the Burning Monolith | Origin Spark (Phyx) + Origin Cradle (Phya) = Origin Core | The Arbiter of Divinity | Origin Spark, Origin Cradle, Origin Core (repeat keys from The Matriarch Halls / The Patriarch Halls) |
| Breach | Monastery of the Keepers (south) | Breachstone reveals a Breach Stronghold; Esh and Tul at its core drop a Breachlord Sac | Xesht, We That Are One | Breachstone (from 300 Breach Splinters), Breachlord Sac |
| Delirium | The Withered Hollow (southwest) | Delirium fog over connected maps; one becomes a Simulacrum at 100% Deliriousness | The Raven Trickster | Simulacrum, Raven's Reflection |
| Ritual | Caer Tarth (west) | Tribute buys An Audience with the King; kill The King in the Mists, bring the Head of the King, run the five-map Rite of the Nameless | The Bodach | An Audience with the King, Head of the King |
| Expedition | Ruins of Kingsmarch (southeast) | Logbook trail of four Kalguuran tombs (Medved, Vorana, Uhtred, Olroth) | The Aberration | The Triskelion Reforged (Shattered Triskelion shards) |
| Abyss | The Well of Souls (east) | Close the three Abyss wounds near the Well | Vessel of Kulemak | Kulemak's Invitation |
| Temple of Atziri | Vaal Ruins (northeast) | Ancient Beacon reveals the ruins; temple console | Atziri, the Red Queen (also Xipocado, Royal Architect) | not documented on the wiki page (`Call of the Shadows` is a pinnacle key in the data; its boss is unverified) |

Unclear from the sources: what Cowardly Fate, Deadly Fate and Victorious Fate open (fragments in the data,
traded on poe.ninja). Check before relying on them.

**Atlas Masters** give missions and their own small specialisation trees: Doryani (Corrupted Nexus maps),
Hilda (Great Beast hunts) and Jado (Anomaly maps).

Other Atlas features: Towers (reveal the area, reward a tablet; Precursor Towers on the Fortress walls give 4
Atlas points), Corrupted Nexus areas and the Cleansed areas they leave, Cities with Citadels, Anomaly maps, and
the Reliquary Vault (northeast of the start) where reliquary keys (`The Arbiter's Reliquary Key`,
`The Trialmaster's Reliquary Key`, `Twilight Reliquary Key`) open foil uniques.

## Atlas passive trees

- One **core tree** plus one small tree per encounter (Breach, Delirium, Ritual, Expedition, Abyss ...) and the
  three Atlas Master specialisations.
- **Points:** core tree from the Fortress (see 1.0 below). Encounter trees from completing that encounter's maps
  near its hub, plus points per pinnacle kill (Expedition: only from its bosses). There is no cap: everything
  can eventually be allocated.
- **No respec** of Atlas points (pre-1.0 wiki). Keystones have options you can switch freely. Higher core nodes
  only apply to maps above a minimum area level.
- Which nodes to take is a farming decision: see `docs/farming/README.md` and the sources listed there.

## 1.0 changes (`sources/patch-notes/1.0.0.md` "Endgame Changes")

- **The core Atlas tree is rebuilt**: far fewer nodes, 75 points to complete it, difficulty-raising nodes
  are now optional multi-choice nodes. GGG expects most players to finish it around their first Fortress pinnacle
  kill.
- **Core points now come only from Fortress maps with icons, or quest objectives**, with many more available than
  needed. The old mechanic that completed Fortress maps for you is removed.
- **League pinnacle bosses give 3 Atlas points (previously 6)**, Expedition excepted. The pre-1.0 wiki page
  already says 3, so one of the two is out of date: logged in `docs/known-gaps.md`.
- Crisis Fragments, Origin Cradle and Origin Spark no longer scale with the tablet "increased Waystones found"
  modifier (they still scale with waystone chance on the waystone itself).
- The Jade Isles, Sacred Reservoir, Derelict Mansion, Sealed Vault, The Patriarch Halls and The Matriarch Halls
  can now be failed (no repeat after death).
- **Omen of Chaotic Rarity, Quantity, Monsters and Effectiveness are no longer obtainable** ("League
  Changes"), so the wiki's waystone-crafting advice that uses them is out of date.
- Atlas Master options changed (Doryani, Jado); Twilight Reliquary and Corrupted Precursor Beacon got more
  unique rewards.
- **Conquerors of Wraeclast league**: an endgame stronghold with one of three factions, castles to conquer
  (treasury rooms drop a new reforging material that adds locked fractured mods), commanders you can send
  with troops and waystones to clear maps for you in real time, and a global faction war over 100+ castles
  whose holders get item rarity and special maps. Details beyond the notes are unknown until launch.
  Fixes since launch: 1.0.0b (2026-12-14, `sources/patch-notes/1.0.0b.md`) fixed seven Conquerors bugs (troops stuck in
  catapults, the troops slider, re-entering battle portals, Rare Monsters at the end of missions not dropping a key
  when their corpses were destroyed, Crimson Amulets from the Forged in Blood encounter dropping only as normal
  rarity, Varric's Act 3 missions). The 1.0.0b Hotfix (2026-12-15, mirror text) lets you **reattempt a Conquerors
  battle in Endgame Maps by respawning**; before, dying ended the mission.

## Gaps

- No Atlas tree data in the repo: neither GGG's tree export nor RePoE includes it. Use the in-game tree or a
  planner site after 1.0.
- Boss mechanics and recommended damage/defence thresholds are not covered. Path of Building's default enemy is
  a pinnacle boss (`docs/pob.md`), which is the closest check available.
