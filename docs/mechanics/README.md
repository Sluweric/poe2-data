---
verified_patch: 1.0.0.2.4 data (glossary) + 1.0.0 notes (values in tables are 1.0)
confidence: high for formulas (game glossary + PoB code, 0.5); 1.0 changes from the notes; open items listed
sources: PoB-PoE2 dev 8909711 (CalcOffence, CalcDefence, Data.lua, QuestRewards.lua), data/keywords.jsonl, sources/patch-notes/1.0.0.md
---
# Core mechanics cheat sheet

`data/keywords.jsonl` holds the game's own glossary (term + definition, 1,000+ entries). Search it before
explaining any keyword. Path of Building's calculation code is saved under `raw/<patch>/pob-src/` after
`scripts/fetch.py` runs.

## Damage order of operations (hits)

For how to use this to decide what to invest in, see `docs/scaling.md`.

1. **Base damage**: weapon (attacks) or gem level (spells), plus flat added damage.
2. **Conversion, then gain**, in two steps: first conversion built into the skill, then conversion from all other
   sources. Order of types: Physical, Lightning, Cold, Fire, Chaos. "Gain X% of damage as extra Y" happens in the
   same steps and is based on the source type's damage at that point (after anything converted into or away from
   it) [glossary `Conversion`, `Gain`; PoB `CalcOffence.lua` calcGainedDamage].
3. **Converted or gained damage scales only with modifiers to its final type** (plus generic ones such as
   "increased Damage" or "Spell Damage"). Fire converted to Lightning uses Lightning mods, causes Shock, and no longer
   uses Fire mods or causes Ignite. This is different from PoE1. Damage over time cannot be converted or gained.
4. **Increased/reduced**: all applicable percentages are added into one multiplier. **More/less**: each is its own
   multiplier.
5. **Critical hit**: default +100% Critical Damage Bonus (2x damage). Increased crit chance multiplies the base crit
   chance of the weapon or skill (100% increased on 7% gives 14%) [glossary `Critical`].
6. **Enemy mitigation**: armour (physical), then resistance minus penetration. Penetration only lowers resistance to
   0% at most and only for hits, never ailments [glossary `Penetration`]. Exposure lowers the resistance itself and
   can make it negative; magic/rare/unique enemies take 15/30/50% less Exposure effect [glossary `Exposure`].

A mod applies only if the damage or skill has the right type: "spell damage" needs a spell, "projectile damage"
needs projectile damage, element mods need that element (after conversion).

## Formulas (from Path of Building's code and the game glossary, 0.5 values)

| Mechanic | Formula or value | Source |
| --- | --- | --- |
| Armour | damage reduction % = armour / (armour + 10 x raw hit damage); max 90% for players (75% for monsters). Better against small hits | PoB `CalcDefence.lua` armourReductionF, `Data.lua` ArmourRatio |
| Evasion (you being hit) | monster hit chance = 1 - 0.95 x evasion / (evasion + 4 x accuracy); evade chance capped at 95% | PoB monsterHitChance |
| Your accuracy | hit chance = 1.25 x accuracy / (accuracy + 0.3 x enemy evasion), 5% minimum; attacks lose accuracy with distance (from 20 to 90 units, up to 90% penalty) | PoB hitChance, AccuracyFalloff* |
| Deflect | chance = 100 - (accuracy / (accuracy + 0.12 x deflection rating) x 150 - 50), max 95%; a deflected hit deals 40% less damage | PoB deflectChance; glossary `Deflect` |
| Energy Shield | recharges 12.5% of max per second after 4 s without losing ES; chaos damage removes twice as much; bleed and poison bypass it | PoB constants; glossary `EnergyShield` |
| Block | stops all damage of the hit (you are still stunned by it); default maximum block 50% (character constant, verify), 90% hard cap in PoB | glossary `Block`; PoB BlockChanceCap |
| Resistances | 75% default max, can never go above 90% | glossary `MaximumResistances` |
| Ignite | 20% of the hit's final fire damage per second, 4 s (5 s in 1.0); chance comes from Flammability | glossary `Ignite`; notes |
| Poison | 20% of pre-mitigation physical + chaos hit damage per second, 2 s (4 s in 1.0); needs a poison chance source | glossary `Poison`; notes |
| Bleeding | 15% per second in 0.5 (30% in 1.0), 5 s (8 s on monsters in 1.0); +100% while target moves or Aggravated | glossary `Bleeding`; notes |
| Shock | target takes 20% increased damage; 1% chance per 4% of the target's ailment threshold dealt | glossary `Shock` |
| Chill | 30% minimum (smaller chills are ignored), 50% default max; 8 s on non-players | glossary `Chill` |
| Recently | the past 4 seconds | glossary `Recently` |
| Leech | recovers over 1 s; only one instance per resource at a time | glossary `Leech` |

## Gem rules (glossary `SupportGem`, `SupportGemCategory`, `KalguuranSupportGemLimit`)

- A support only affects the skill gem it is socketed in.
- **You cannot use the same Lineage support on more than one skill.** Ordinary supports can be used on several
  skills; supports that give global benefits to persistent (reservation) skills are also limited to one.
- Two supports of the same category cannot be in the same skill.
- Each support adds about 5 to the attribute requirement (cumulative).
- Kalguuran supports: 1 at level 1, up to 6 at level 80.

## Passive points

0.5: 99 from levels plus 24 from quests (12 rewards of 2, Acts 1-4 plus Interludes) = 123, plus 24 weapon-set
points equal to the quest points, and 8 ascendancy points [PoB `Data/QuestRewards.lua`, `Modules/Build.lua`].
1.0 removes the Interludes and adds Acts 5 and 6; the new quest point total is not stated. Verify in game.

## What is still uncertain (tracked in `docs/known-gaps.md`, "Verify after the 1.0 release")

- **1.0 formula changes**: the notes do not mention changes to the armour, evasion or deflect formulas, so the 0.5
  formulas above are assumed to still hold. Confirm with PoB after it updates to 1.0.
- **Enemy defences (decided)**: use PoB's generic pinnacle boss (level 82, 50% elemental, 0% chaos resistance;
  standard boss 30%) as the neutral target. Real bosses vary; no per-boss data is planned.
- **Stun and ailment thresholds** for players: the glossary describes buildup but not exact formulas; use PoB.
- **Glossary is 1.0 text** since the 2026-12-12 rebuild; it matches the 1.0 table below (checked: Exposure,
  Ignite, Poison, Bleeding, Armour Break, Critical Weakness, Arcane Surge).

## Ailments and debuffs (1.0 values)

| Effect | 1.0 baseline |
| --- | --- |
| Ignite | 5 s base duration (was 4) |
| Poison | 4 s base duration (was 2); Necrotic Poison ignores the poison limit; gas clouds apply one Necrotic Poison while inside |
| Bleeding | magnitude 30% of the hit's pre-mitigation physical damage per second (was 15%); 8 s on monsters |
| Exposure | -30% to elemental resistances by default (was -20%) |
| Critical Weakness | +1% total crit chance per stack, 8 s, max 10 stacks |
| Armour Break | 15 s; Fully Broken Armour 25% increased physical damage taken; Sundered +25% more |
| Impale | default limit 20 stacks; easier to apply; Festering Wounds from extracting Impale on Poisoned enemies last 8 s (1.0.0b, was 4; `data/keywords.jsonl` `FesteringWounds`) |
| Withered | 5% increased damage over time taken per stack, up to 10 |
| Jagged Ground | 4 s base, slows enemies 40% |
| Freeze / Pin consumption | normal/magic 1x, rare 2x, unique 3x |
| Corrupted Blood | reworked into extra life loss when taking damage, capped at half max life |
| Arcane Surge | 8 s |
| Charm slots | up to 6 |

## Critical hits after 1.0

Increased crit chance was removed from almost all of the tree; martial weapon crit mods became local
increased %. Expect crit builds to rely on base crit of weapons/skills, local mods and conditional
"damage on crit" scaling rather than stacking tree crit chance.

## Defence basics

- Armour reduces physical hit damage; Evasion gives a chance to evade hits; Energy Shield absorbs damage before
  life and recharges; Block and Deflect reduce or avoid hits; resistances cap at 75% by default.
- Stun and ailment thresholds decide how easily you are stunned or ailed. Indomitable Will (1.0 keystone)
  links energy shield/mana to these thresholds.

Use Path of Building PoE2 to check exact numbers for a build; this page is for reasoning, not final math.
