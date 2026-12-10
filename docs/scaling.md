---
verified_patch: 0.5.5 formulas (game glossary, Path of Building) + 1.0.0 notes
confidence: the method is general; numbers in examples come from one PoB run (2026-12-10) and are illustrations
sources: docs/mechanics/README.md, data/keywords.jsonl, data/skills/*.jsonl, docs/pob.md, docs/synergy.md, sources/patch-notes/1.0.0.md
---
# How a skill's damage scales: start every build here

Before choosing items, uniques or passives, write down how the skill turns stats into damage. Then put each
next investment where it multiplies the most. This page is the mindset; `docs/build-planning.md` is the
step-by-step order, and `docs/pob.md` has the tools that measure each step.

## The one idea

Damage is a **product of layers**. Inside a layer, bonuses **add**; between layers, they **multiply**.

So one more bonus is worth *bonus / what that layer already has*. 10% increased damage on a build with 300%
increased is worth 10 / 400 = 2.5%. The same 10% as a "more" multiplier is worth 10%. A layer you have barely
touched is the cheapest damage in the build, and a layer you have stacked is the most expensive.

**Strong builds come from layers that are both big and balanced, plus one interaction that adds a layer or
multiplies an existing one.** Look for those, in that order.

## Step 1: write the skill's equation

```
damage per second = hit damage per use x hits per use x uses per second x targets hit   (+ ailment damage)

hit damage = base damage
           x (1 + sum of increased)                 one layer: every "increased/reduced" that applies
           x each "more/less" separately            one layer per source
           x (1 + damage gained as extra types)     each extra type is scaled again by that type's mods
           x crit factor                            1 + crit chance x crit damage bonus
           x enemy factor                           1 - (resistance - penetration), armour for physical
```

| Layer | What feeds it | How it stacks | Where to look in the repo |
| --- | --- | --- | --- |
| Base damage | Weapon damage (attacks) or gem level (spells), flat added damage (scaled by the skill's damage effectiveness), skill level | Adds; local weapon mods change the weapon's base before anything else | `data/skills/actives.jsonl` `levels`, `data/items/bases.jsonl`, `data/mods/pools/<class>.json` |
| Increased | Tree, items, jewels; "increased Damage", the damage type, the skill type (Attack, Spell, Area, Projectile, Melee) | All add into one sum | `scripts/tree.py find`, `data/mods/mods.jsonl` |
| More | Support gems, some skills, ascendancy, a few uniques and keystones | Each multiplies on its own | `data/skills/supports.jsonl` `effects`, `indexes/support-compat.json` |
| Extra damage | "Gain X% of damage as extra Y", conversion | Each gained type is scaled again by generic mods plus that type's mods (glossary `Gain`, `Conversion`) | `data/keywords.jsonl`, mods and uniques by text |
| Crit | Base crit chance (weapon or skill), increased crit chance, crit damage bonus (base +100%) | Chance: base x (1 + increased). Damage: (100% + added bonus) x (1 + increased bonus) | glossary `Critical`, `CriticalDamageBonus` |
| Enemy | Penetration (hits only, not below 0%), Exposure (can go negative), curses, Shock, armour break | Lowers what the enemy removes; worth more against high-resistance targets | `docs/mechanics/README.md` |
| Hits per use | Repeats, projectiles, overlapping areas, clones or images | Multiplies | skill text, `skill_types` |
| Uses per second | Attack or cast speed, cooldown, the meta skill or trigger that fires it, totems, minions | Multiplies, but only if the skill's speed actually scales with it | skill text, `levels` ("added attack time", cooldown) |
| Targets | Area size, chaining, pierce | Clear speed more than boss damage | skill text |
| Ailments | Ignite, poison and bleed take a share of the hit | Scale with hit damage plus ailment magnitude and duration | `docs/mechanics/README.md` ailment table |

Defences come before more damage (`docs/build-planning.md` step 6), but the same rule applies to them: armour,
evasion, ES, life and resistances are layers too.

## Step 2: read the skill, not its name

From `grep '"name":"<Skill>"' data/skills/actives.jsonl` and the newest patch notes:

- **Where the base comes from.** For an attack it is the weapon, so local weapon mods are the biggest base lever.
  For a spell it is the gem level, so "+levels" is the base lever.
- **Damage types**: what it starts as, any conversion built into the skill, and so which type mods apply.
- **Tags and `skill_types`** (Attack, Spell, Melee, Area, Projectile, Strike, Channel, Meta) decide which
  "increased" and which supports apply.
- **Speed**: does the skill scale with speed? A fixed "total attack time", a cooldown or a meta skill that sets
  the rate can make attack speed worth nothing on the skill itself and everything on whatever fires it.
- **Delivery**: who uses it. Images, totems, minions and triggers change which layer "uses per second" is, and
  which conditions hold. "Close to you", "skills you use yourself" and "Combo" may never be true for them.

## Step 3: measure the layers

`python3 -I scripts/pob.py weights <build>` lists each layer's totals with their sources, and the damage gain from
one more generic bonus of each kind. With no build yet, `scripts/pob.py nodes <Class> "<Skill>"` ranks passives for
a bare character. Read the result as a list of exchange rates:

- **Increased is saturated** when 10% increased is worth less than about 3%.
- **More** is always worth its face value. Check that each "more" you have is really active (condition, distance,
  combo).
- **Flat additions pay most where their layer has big increases on top.** Base crit chance is multiplied by your
  increased crit chance. Added crit damage bonus is multiplied by your increased crit damage bonus. Flat added
  damage is multiplied by everything, and scaled by the skill's damage effectiveness first.
- **Extra damage of a new type** is worth more when generic increases are high and the enemy resists that type
  less. Chaos against 0% chaos resistance is the common case.
- **A stat reading 0 is a question, not an answer.** PoB may not model it: speed under a meta skill, weapon set 2,
  conditions off in Configuration (`docs/pob.md`).

## Step 4: invest in the smallest layer

Pick the layer with the best exchange rate, then find every source of it:

| Source | Tool |
| --- | --- |
| Passive tree | `scripts/tree.py find "<stat text>"`, `scripts/tree.py near <Class> 40` (keystones) |
| Item mods and which slots roll them | `data/mods/mods.jsonl`, `data/mods/pools/<Item class>.json`, `scripts/odds.py` |
| Support gems | `indexes/support-compat.json`, `scripts/pob.py supports <build>` |
| Uniques | `data/uniques/uniques.jsonl` by mod text, `scripts/pob.py uniques <build>` |
| Runes, soul cores, other socketables | `data/items/socketables.jsonl` |
| Ascendancy | `data/tree/nodes.jsonl` (`ascendancy` field) |
| Buffs, curses, enemy debuffs | `data/skills/actives.jsonl`, `docs/mechanics/README.md` |

After each change, measure again. The weakest layer moves as you invest.

## Step 5: look for multipliers on multipliers

This is where builds go above their intended power. The patterns to look for:

1. **A flat stat under a stacked increase.** With 360% increased crit damage bonus, +25% added crit damage bonus
   counts 4.6 times: the crit multiplier rises by 1.15, not 0.25. The same holds for local weapon mods under global
   increases.
2. **A stat that feeds delivery.** Anything that adds images, repeats, totems or uses per second multiplies every
   other layer. Example: Power Charges that each create extra images.
3. **Stat-to-damage converters.** A keystone or unique that turns a defence or attribute into a damage layer
   ("per 10 Energy Shield", "per Intelligence") lets the same item stats count twice.
4. **New damage types and enemy debuffs.** Gain-as-extra adds a type the enemy resists less. Exposure, Shock and
   Critical Weakness multiply all damage of their kind and need no items in your damage slots.
5. **One effect, several layers.** A support whose "more" also adds area, or a buff that gives both speed and
   damage, counts in each layer it touches.
6. **A mechanic the skill makes, paid off elsewhere.** A skill that Shocks, spends an Infusion or builds Combo opens a
   second set of nodes, ascendancy notables, uniques and supports that need, spend or scale that mechanic. Find them
   with `python3 -I scripts/synergy.py skill "<Skill>"` (and `asc "<Ascendancy>"`), keep the ones that land in your
   weakest layer, and check each condition holds for how the skill is used (`docs/synergy.md`).

A combo that GGG later patches by name in the notes was above intended. Treat such combos as temporary and
re-check them after every patch.

## Step 6: check before you invest

- Every condition holds for how the skill is used (who uses it, distance, combo, "empowered").
- Every piece is checked against the newest `sources/patch-notes/` file and `data/uniques/uniques.jsonl`
  `patch_changes`. Old items keep old values unless the notes say a Divine Orb updates them.
- Defences stay intact: resistances capped, EHP not falling (`scripts/pob.py swap` warns about both).
- Gain per divine is worth it (`docs/trading/README.md`).

## Worked example (Whirling Assault in Hollow Form, 2026-12-10, 0.5 rules)

- Equation: an attack, so the base comes from the weapon. A meta skill (Hollow Form) sets uses per second and adds
  images, and PoB shows damage per use only.
- Measure: crit damage bonus had 360% increased on the base 100% added, and crit chance had 213% increased on a
  weapon base with +1% added. So +20% added crit damage bonus was worth +13.7%, and 10% increased damage +2.7%.
- Invest: crit suffixes on the weapon, Mageblood's crit and damage legacies, and a "more" support in place of an
  area support. Together they gave +207% per image.
- Patterns: Power Charges creating images was a delivery multiplier. 1.0 removes it by name ("You cannot gain
  Power Charges while using this Skill").
- Patch check: 1.0 removes most increased crit chance from the tree. Crit chance mods on new martial weapons become
  increased local crit chance (57-66% at tier 1) instead of flat +%, while existing items keep theirs
  (`sources/patch-notes/1.0.0.md`). The crit layer stays worth chasing, through other sources.
