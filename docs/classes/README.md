---
verified_patch: 1.0 tree export (GGG, fetched 2026-12-11) + 1.0.0 patch notes, hotfixes 1-9, 1.0.0b and its hotfix + pre-launch reveals (fetched 2026-12-10)
confidence: class and ascendancy names official; node text for all ascendancies (incl. Knight, Master at Arms, Assassin, Infiltrator) from the 1.0 tree export; verify everything marked "verify" after launch
sources: data/tree/classes.json, data/tree/nodes.jsonl, sources/patch-notes/1.0.0.md ("New Class", "Ascendancy Changes", "Bug Fixes — Ascendancy Classes"), GGG press release https://www.pathofexile.com/forum/view-thread/4013917 (2026-11-12), poe2wiki pages Ascendancy_class, Knight, Master-at-Arms, Assassin, Infiltrator, Ascension_trials, poe2db.tw/us/Knight
---
# Classes and ascendancies

What exists at 1.0, what the repo's data already holds, and what changed. Tree and gem data are 1.0 since
2026-12-12; uniques are still 0.5, so the patch notes win there (see `CLAUDE.md`).

## Coverage at a glance

| Topic | In `data/` (0.5.5) | 1.0 status | Where to read |
| --- | --- | --- | --- |
| 12 classes, start nodes, base attributes | Yes, all 12 (`data/tree/classes.json`) | Same 6 shared starts; Duelist and Shadow become playable | This doc, `docs/tree/README.md` |
| 23 existing ascendancies, full node text | Yes (`data/tree/nodes.jsonl`, `ascendancy` field) | Many changed; some nodes removed or added (table below) | Patch notes "Ascendancy Changes" |
| Abyssal Lich node variants | Yes (`class_variants` on Lich nodes, 13) | Umbral Souls bonuses changed | Patch notes "Abyssal Lich" |
| Duelist and Shadow ascendancies | Only empty placeholder trees (`Duelist1-3`, `Shadow1-3`, 17 blank nodes each) | Knight, Assassin, Infiltrator and Master-at-Arms at launch (Master-at-Arms confirmed by Hotfix 4, below) | This doc; exact node text only after the 1.0 export |
| Duelist and Shadow skills (~55) | Yes since 2026-12-12 (`data/skills/actives.jsonl`, `pob_listed: false` until PoB's gem list has them) | Names in patch notes "New Class" | `docs/skills/README.md` |
| Ascension trials and points | Glossary only | No change mentioned in the 1.0 notes | "Ascension" below |

## Classes

Ten classes are playable at 1.0 (press release). Marauder and Templar exist in the tree data but are not playable.
Each start position is shared by two classes; they differ only in ascendancies and base attributes.

| Start node | Class | Base Str/Dex/Int | Ascendancies at 1.0 |
| --- | --- | --- | --- |
| 47175 | Warrior | 15 / 7 / 7 | Titan, Warbringer, Smith of Kitava |
| 47175 | Marauder | 15 / 7 / 7 | not playable |
| 50459 | Huntress | 7 / 15 / 7 | Amazon, Spirit Walker, Ritualist |
| 50459 | Ranger | 7 / 15 / 7 | Deadeye, Pathfinder (third slot unnamed in data) |
| 54447 | Sorceress | 7 / 7 / 15 | Stormweaver, Chronomancer, Disciple of Varashta |
| 54447 | Witch | 7 / 7 / 15 | Infernalist, Blood Mage, Lich (alternate: Abyssal Lich) |
| 50986 | Mercenary | 11 / 11 / 7 | Tactician, Witchhunter, Gemling Legionnaire |
| 50986 | **Duelist (new)** | 11 / 11 / 7 | **Knight**, **Master-at-Arms** (playable since launch, Hotfix 4) |
| 44683 | Monk | 7 / 11 / 11 | Martial Artist, Invoker, Acolyte of Chayula |
| 44683 | **Shadow (new)** | 7 / 11 / 11 | **Assassin**, **Infiltrator** |
| 61525 | Druid | 11 / 7 / 11 | Oracle, Shaman (third slot unnamed in data) |
| 61525 | Templar | 11 / 7 / 11 | not playable |

Duelist and Shadow base attributes are confirmed by the 1.0 game data (RePoE 1.0.0.2.4 `characters.json`,
2026-12-12).

### Duelist (patch notes "New Class: The Duelist")

Swords (over 20 one-hand and 20 two-hand sword bases). 23 new skills: Arcane Parry, Blade Conduit, Blade Plunge,
Bloodied Blade, Charged Slash, Cyclone, Earthrend, Echoing Strikes, Engage, Eviscerate, Gladiator's Prowess,
Haemorrhage, Intimidate, Perforate, Rain of Steel, Rending Dash, Sand Scour, Sandblast, Seething Metal, Slicing
Winds, Shock and Awe, Skewer, Worldcutter. Tree: 140 new Duelist nodes in the Duelist/Mercenary area, keystones
Emergency Aid and Trarthan Ingenuity. (The notes first said Dance with Death moves there; GGG's addendum,
fetched 2026-12-11, removed that keystone instead: `sources/patch-notes/1.0.0.md` "Updates for 11/12/26 (NZT)".)

### Shadow (patch notes "New Class: The Shadow")

Daggers and traps (over 20 dagger and 20 trap bases). 29 new skills: Blade of Night, Blade Vortex, Cloak of
Darkness, Cluster Trap, Cobra Lash, Concussive Trap, Contingency Plan, Detonate, Duplicity, Eclipse, Electrocution
Trap, Ethereal Knives, Fire Trap, Freezing Trap, Grim Bargain, Jagged Edge, Nightmare, Null Trap, Pestilent Volley,
Poison Trap, Scrap Collector, Shadow Assault, Shadow Extraction, Shroud, Viper's Bite, Viper Strike, Weaver's Trap,
Whirling Blades, Whispers of the Damned. Tree: 166 new Shadow nodes in the Shadow/Monk area, keystone Embrace the
Night (Nightguard instead of Spirit).

Class mechanics from the press release (not yet in the glossary data, verify wording in game): Stealth that resets
its cooldown on kill; traps laid while in Stealth detonate in order on leaving it; Shades (shadow copies that
replicate attacks); a new resource, Darkness, that empowers strikes from Stealth; Eclipse makes every attack a
stealth strike for a time.

## New ascendancies

GGG's 1.0 tree export (fetched 2026-12-11) has the exact node text: `grep '"ascendancy":"Knight"'
data/tree/nodes.jsonl` (export names: Master at Arms, Knight, Assassin, Infiltrator). Every notable name below,
from GGG's reveals as transcribed on poe2wiki, is in the export. Read the node text before planning numbers.

**Knight (Duelist).** Official description: War Banners, a Squire companion that can be equipped and uses melee
skills, and a mounted charge. Notables: Glorious Entrance (Liberator's Chariot), Bannerlord (choose one: Maraketh,
Vaal, Karui, Ezomyte or Kalguuran Standard), Lead the Crusade (choice of more damage or less damage taken against
packs or rare/unique enemies), Honourbound (Honourbound Blade, Valour), Oathsworn (Shrine buff), Esteemed Mentor
(Summon Squire), Righteous Bastion (Guard from blocked damage).

**Master-at-Arms (Duelist).** Choice-heavy tree: Formative Years (Blades of the Blackguard, Blood of the Arena or
Sand of the Dunes), Traditions of Combat (Vaal, Karui or Maraketh Artefacts), Defensive Styles, Lessons in War (Forge
of the Molten One / fire, Tempest of the Snowy Peaks / cold, Conduit of the Stormy Seas / lightning, each unlocking
its own follow-up notables), Manifold Master (a third weapon set with a Weapon Mastery bonus per set).

**Assassin (Shadow).** Notables: Reaper's Touch, Soul Collector (Killstreak), Lethal Venom (Necrotic Poison),
Prospero's Blade (Prospero's Coins from unique bosses; Hotfix 7, 2026-12-13, fixed some higher tier modifiers on
Prospero's Coins that could not generate), First Blood (Bloodstalker), Into the Shadows (Veil of Night or
Elusive Shade: deflection while in Stealth), Dark Fortune (Darkness as a barrier against physical damage), Marked for
Death (Assassin's Mark). 1.0.0b (2026-12-14, `sources/patch-notes/1.0.0b.md`) fixed Death's Dagger sometimes not
Triggering from Deathtouched enemies that died from Damage over Time, and Dark Fortune's Darkness Regeneration not
making Eclipse gain Glory. The same patch fixed the Target: Cadigan's Forge Ascendancy Skill granting less Ward than
intended, and the Embrace the Night keystone preventing honour loss in Trials of the Sekhemas.

**Infiltrator (Shadow).** Notables: Stolen Sight (blind), Perfect Crime (Shades when hit), Leave No Trace (area Fire
skills become Detonators), Expert Planning (extra use of cooldown skills), three "Target" heists (Maligaro's Workshop,
The Lord's Labyrinth with Dart Traps, Cadigan's Forge with Leylines / Conductive Runes / Fragments of the Past), and
The Grand Heist (Maligaro's Perfection item, Izaro's Prototype totem or Cadigan's Masterwork sentry).

### Open question: is Master-at-Arms playable at launch?

Sources disagree. The press release (2026-11-12) says the Master-at-Arms "will arrive at a later date". The 1.0
patch notes (posted 2026-12-08) list "New Ascendancy: The Master at Arms" with no details. The 1.0 tree export
(fetched 2026-12-11) has a full Master at Arms tree (37 nodes, 28 notables incl. choice options, Manifold Master
grants 6 weapon set points), so it is likely playable.
**Answered 2026-12-13: playable.** 1.0.0 Hotfix 4 (2026-12-12, `sources/patch-notes/1.0.0-hotfix-4.md`) fixed a bug where
Master-at-Arms characters could not unallocate Manifold Master, which only happens if players have the ascendancy.
The same hotfix fixed Titan's Hulking Form increasing the effect of Campaign Character Bonuses.

## 1.0 changes to existing ascendancies (summary)

Exact text: `sources/patch-notes/1.0.0.md` "Ascendancy Changes". All multi-choice nodes now show as a list, and
existing characters must reselect their choices. Since the 1.0 export (fetched 2026-12-11) `data/tree/nodes.jsonl`
has the 1.0 nodes, so the removed and renamed nodes below are gone from the data.

| Ascendancy | 1.0 change | Size |
| --- | --- | --- |
| Infernalist | Pyromantic Pact reworked into a skill (extra fire based on current mana); Hellhound no longer a Companion, gains a Command; new Loyal Pack (+2 hounds), Vassal of K'Tash (Demon Magus), Infernal Covenant (choose Beidat / Ghorr / K'Tash); Beidat nodes reserve 33% life; Altered Flesh now 15% phys as fire; Bringer of Flame, Grinning Immolation, Seething Body removed. | Rework |
| Blood Mage | New Dominion of Blood (Dominate curse, temporary minions); Blood Barbs now grants Exsanguinate; Sanguine Tides now Blood Reservoir and requires Vitality Siphon; Gore Spike removed. | Rework |
| Acolyte of Chayula | New Order of the Keepers (Keeper of the Flame companion), Shared Teachings (Dreamer's Path), Herald of the Dreamer (Herald of Chayula); Unravelling becomes a 4-way choice (chaos counts for freeze, ignite or shock); Chayula's Gift adds 20% phys taken as chaos; Inner Turmoil removed. | Rework |
| Gemling Legionnaire | Advanced Thaumaturgy quality bonuses rewritten for about 75 skills, mostly weaker | Large |
| Invoker | Blizzard / Thunder nodes 15% extra damage (was 10%); Unbound Avatar 50% more elemental damage and all damage contributes to all four elemental ailments; Elemental Expression is now an attack; 25% less Evasion (was 35%) | Medium |
| Spirit Walker | Several tamed unique beasts changed, two new (The Vermin Lord, Siro); Primal Bounty retuned; two nodes renamed (The Catha's Guidance, The Mórrigan's Balance). | Medium |
| Pathfinder | Running Assault 40%, Sustainable Practices 60%; all concoctions hit harder | Buff |
| Warbringer | Turtle Charm 15%, Wooden Wall 30%; Ancestral Spirits gain extra effects; block smalls 8% | Medium |
| Smith of Kitava | Heat of the Forge retuned; Living Weapon manifested weapons deal 50% more damage | Buff |
| Martial Artist | Hollow Form: cannot gain Power Charges while using it; Fist of Stone glove mods lower (crit +2%, AoE 22%, ES recharge 33%) and per-level mods now per 2 levels | Nerf |
| Abyssal Lich | Umbral Souls: every skeleton type grants a different bonus | Medium |
| Oracle | Harmony Within adds totem cost efficiency; Forced Outcome 50% less crit bonus per miss; First Sting retuned | Small |
| Ritualist | Blood Boil reworked around Corrupted Blood | Medium |
| Tactician | Whoever Pays Best now doubles max Glory (unlimited banners is now baseline) | Small |
| Titan | Earthbreaker 35% surpassing aftershock | Small |
| Witch Hunter | Sorcery Ward barrier capped at 5,000 (was 32,000) | Nerf |
| Disciple of Varashta | Kelari's Malediction scales with cooldown recovery; Ruzhan's Trap renamed Ruzhan's Gambit. | Small |
| Lich, Deadeye | Wording only | None |
| Amazon, Stormweaver, Chronomancer, Shaman | Not in "Ascendancy Changes"; Chronomancer has a bug fix | None listed |

Bug fixes that change behaviour are under "Bug Fixes — Ascendancy Classes" (Void Illusion now scales with area
damage, Warbringer spirit buffs now scale with duration, and others).

Tree-wide changes also hit ascendancy builds: almost all increased crit chance, most bleed, poison, impale, armour
break, blind and daze sources, and all max-charge nodes except the old +2 notables were removed from the main tree.

## Ascension

Unchanged in the 1.0 notes. 8 ascendancy points in 4 sets of 2, from the Trial of the Sekhemas (floors 1 to 4) or
the Trial of Chaos (7 trials, 4 trials, 10 trials, then the secret challenge); quest tokens in Acts 2 and 3
(poe2wiki "Ascension trials", pre-1.0 text). With the Interludes removed, which act gives the trial quests is not in
the notes: verify.

## How to use this

1. Read an ascendancy's node text in `data/tree/nodes.jsonl` (`grep '"ascendancy":"Invoker"' data/tree/nodes.jsonl`);
   it is the 1.0 text. Choice nodes list their options as `choice_option` nodes or `variant_effects`.
2. `scripts/tree.py` and `scripts/pob.py` (Path of Building dev, tree 1_0 since 2026-12-11) use the 1.0 tree.
3. The new Duelist/Shadow skills are in the gem data since the 1.0 rebuild (2026-12-12). Skills granted only by
   ascendancy nodes or uniques are not gems, so they are not in `actives.jsonl`; read the node or patch-note text.
