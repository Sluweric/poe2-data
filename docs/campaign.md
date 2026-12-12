---
verified_patch: 1.0.0 (poe2db 1.0 quest data + launch-week guides, 2026-12-12)
confidence: Acts 1-4 high (unchanged since 0.5, PoB and several guides agree); Acts 5-6 medium (guides checked against poe2db, not yet confirmed in game)
sources: poe2db.tw/us/Quest, poe2db.tw/us/Gemcrust_Skull, outputlag.com Act 5 and Act 6 guides (2026-12-12), poe2dex.com/acts, PoB QuestRewards.lua (0.5 list), GGG_Ignis forum post 3813628 (2025-07-20)
---
# Campaign rewards in 1.0 (permanent stats, Spirit, passive points)

1.0 removed the three Interludes (after Act 4) and added Acts 5 and 6. Acts 1-4 rewards are unchanged from 0.5.
The Interludes' rewards moved into Acts 5 and 6, so the totals stay the same: **100 Spirit** and **24 quest passive
points** from the campaign. Every Spirit skull and point book is an item: right-click it, or nothing is gained.

## Spirit (100 from the campaign, all optional content)

| Act | Where | Item | Spirit | 0.5 location |
| --- | --- | --- | --- | --- |
| 1 | Freythorn: The King in the Mists (quest Ominous Altars) | Gembloom Skull | +30 | same |
| 2 | none | | 0 | same |
| 3 | Azak Bog: Ignagduk, the Bog Witch (quest Tribal Vengeance, from Servi) | Gemrot Skull | +30 | same |
| 5 | Blighted Crypt (area level 58), off the Hallowed Tombs: Heart of the Blight / Blighted Revulsion (quest The Blighted) | Gemcrust Skull | +40 | Interlude 2, Lythara in Kriar Village |
| Endgame | Expedition remnant near the Ruins of Kingsmarch | Uhtred's Boon | +10 | same |

poe2db's 1.0 item text for Gemcrust Skull: "Explore the Blighted Crypt". One guide (outputlag campaign overview,
2026-12-11) says Lythara now appears in Act 3's Foreboding Village; whether she still drops anything is unconfirmed.

Spirit timeline: 30 from Act 1 to Act 3, 60 from Act 3 to Act 5, 100 from Act 5 on. More needs gear:

- Amulet or body armour prefix `IncreasedSpirit1-5` (`data/mods/mods.jsonl`): +(30-33) at item level 16, +(34-37) at 25,
  +(38-42) at 33, +(43-46) at 46, +(47-50) at 54; body armour goes to +(57-61) at 78.
- Sceptre: 100 base Spirit (off-hand, only for builds that can hold one). Solar Amulet implicit +(10-15).
- Rune of the Blossom (body armour socket): "+50 to Spirit", "-1 to Spirit per 2 Levels" (`data/items/socketables.jsonl`),
  so +33 at level 35, +25 at level 50. Soul Core of Azcapa: +15 Spirit in a martial weapon (crossbows included).

### Spirit is reserved per weapon set

Persistent skills can be set per weapon set, and each set reserves from the full Spirit pool only while it is
wielded: "Weapon-set reserves can be customised independently so that the allocations swap depending on which set
you are wielding" (GGG_Ignis, forum thread 3813628, 2025-07-20). Path of Building models the same: a skill reserves
only in its own set unless it has the `ReserveInAllSets` type (e.g. Eternal Rage). So 30 Spirit can run one 30-cost
buff in set 1 and another in set 2. The buff is only active while its set is wielded. Spirit from gear in one set
(sceptre, shield) only counts in that set.

## Passive points (24 from quests)

Each reward is 2 points (books, a heart, a tattoo). Game text on the books: "Right-click to gain two Weapon Set
Passive Skill Points".

| Act | Rewards (2 each) | Points |
| --- | --- | --- |
| 1 | The Crowbell (Hunting Grounds), Una's Lute (Ogham Farmlands, quest The Lost Lute) | 4 |
| 2 | Kabala, Constrictor Queen (Keth), The Final Letter (Deshar, quest Tradition's Toll) | 4 |
| 3 | Mighty Silverfist (Jungle Ruins), Sacrificial Heart at the Aggorat altar | 4 |
| 4 | The Blind Beast (Isle of Kin), Tattoo of Hinekora (Trial of the Ancestors) | 4 |
| 5 | Book of Specialisation from Thrax (Grand Arena, quest Dear Veronica); second book from Armando, the Showman (Den of Pleasure, quest Pleasure and Pain; poe2dex marks it tentative) | 4 |
| 6 | Oriana, the Fractured (Oriana's Dream); The Beast (Nexus of Nightmare; no area marker, check inventory) | 4 |

Total 24, the same as 0.5, so the planning budget stays 99 level points + 24 = 123 at level 100 (PoB's model).
Not yet confirmed in game: check that total points = level - 1 + quest points so far (e.g. level 40 after Act 3: 39 + 12).

## Other permanent rewards

| Act | Reward |
| --- | --- |
| 1 | +10% Cold Resistance (Beira, Clearfell); +20 maximum Life (Candlemass, Ogham Manor) |
| 2 | +1 Charm slot with 30% charm charges or duration (Valley of the Titans relics); +10% Lightning Resistance (Sisters of Garukhan shrine, Spires of Deshar) |
| 3 | Venom Draught choice (Venom Crypts): 25% Stun Threshold, 30% Elemental Ailment Threshold or 25% Mana Regeneration; +10% Fire Resistance (Blackjaw, Jiquani's Machinarium) |
| 4 | +5% maximum Mana (Silent Hall); Kaom's or Rakiata's Lesson (Tribal Medicine); tattoos: +5 to one attribute or +5% to one resistance per god (Halls of the Dead); flask life or mana recovery (Abandoned Prison) |
| 5 | Mysterious Vial: 5% increased maximum Life (quest Restoring the Supply, Cisterns). Replaces the Interlude's Skullmaw +5% life; may share a flag with Molten One's Gift |

Removed with the Interludes: the Qimah Seven Pillars boons.

## Ascendancy trials

Two campaign trials, either order: Trial of the Sekhemas (Act 2, Balbala's Barya, area level 22) and Trial of
Chaos (Act 3, Chimeral Inscribed Ultimatum, area level 38). Each first completion gives 2 ascendancy points, so 4 by
the end of Act 3. Acts 5 and 6 have none; points 5-8 come from the higher-level trials in the endgame.

## Levels per act (1.0)

Act 1: 1-15, Act 2: 16-31, Act 3: 33-45, Act 4: 46-53, Act 5: 54-60, Act 6: 61-64 (area levels, outputlag 1.0 guide).
1.0 also "adjusted the experience gained throughout the campaign" to reduce underlevelling (patch notes).
