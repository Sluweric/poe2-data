---
verified_patch: 0.5.5 data + 1.0.0 notes (values in tables are 1.0)
confidence: medium; verify edge cases in Path of Building PoE2 before relying on exact numbers
sources: raw pob-src/Modules/Calc*.lua, data/keywords.jsonl, sources/patch-notes/1.0.0.md
---
# Core mechanics cheat sheet

`data/keywords.jsonl` holds the game's own glossary (term + definition, 1,000+ entries). Search it before
explaining any keyword. Path of Building's calculation code is saved under `raw/<patch>/pob-src/` after
`scripts/fetch.py` runs.

## Damage order of operations (hits)

1. Base damage: weapon (attacks) or gem level (spells), plus flat added damage.
2. Conversion and "gain X% of damage as extra Y" (extra damage is based on the pre-conversion amount).
3. Increased/reduced: all applicable percentages are **added** together into one multiplier.
4. More/less: each is its **own** multiplier.
5. Critical hits multiply by the critical damage bonus.
6. Enemy mitigation: armour (physical), resistances and penetration/exposure (elemental, chaos).

A mod applies only if the damage or skill has the right type: "spell damage" needs a spell, "projectile damage"
needs projectile damage, element mods need that element. How converted damage is scaled differs from PoE1;
do not assume the PoE1 "counts as both types" rule. Check `CalcOffence.lua` or test in Path of Building.

## Ailments and debuffs (1.0 values)

| Effect | 1.0 baseline |
| --- | --- |
| Ignite | 5 s base duration (was 4) |
| Poison | 4 s base duration (was 2); Necrotic Poison ignores the poison limit; gas clouds apply one Necrotic Poison while inside |
| Bleeding | magnitude 30% of the hit's pre-mitigation physical damage per second (was 15%); 8 s on monsters |
| Exposure | -30% to elemental resistances by default (was -20%) |
| Critical Weakness | +1% total crit chance per stack, 8 s, max 10 stacks |
| Armour Break | 15 s; Fully Broken Armour 25% increased physical damage taken; Sundered +25% more |
| Impale | default limit 20 stacks; easier to apply |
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
