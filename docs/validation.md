---
verified_patch: 1.0.0.4
confidence: checks run on 2026-12-10 (0.5.5.10) 2026-12-12 (1.0.0.2.4) 2026-12-13 (1.0.0.2.8) and 2026-12-15 (1.0.0.4)
sources: data/, sources/patch-notes/1.0.0.md, poe2db.tw, Craft of Exile
---
# Validation log

Checks that the generated data matches independent sources. Re-run the spirit of these after every rebuild.

| Check | Expected (source) | Data | Result |
| --- | --- | --- | --- |
| Body armour life T1 | +200-214 before 1.0 (1.0 notes "previously") | `IncreasedLife13` +(200-214), mod level 80 | match |
| Staff cast speed T1 | 50-52% before 1.0 (notes) | (50-52)% | match |
| Ring fire damage T1 | 27-30% before 1.0 (notes) | (27-30)% | match |
| Quiver projectile speed T1 | 42-46% before 1.0 (notes) | (42-46)% | match |
| Amulet spell damage T1 | 27-30% before 1.0 (notes) | (27-30)% | match |
| Wand spell levels | up to +4, suffix before 1.0 (notes) | +4, suffix | match |
| Iron Rune on wand/staff | 20/25/30/35% before 1.0 (notes) | Lesser 20, normal 25, Greater 30, Perfect 35 | match |
| Greater/Perfect orb min mod levels | poe2db item pages | 35/50 (Exalt, Chaos, Regal), 44/70 (Transmute, Augment), Ancient bones 40 | recorded in docs |
| Mod tiers vs Craft of Exile | same group, level and ranges | 12,000 of 19,332 CoE tiers matched one-to-one; most unmatched are weight-1 placeholders | ok |
| Tree pathing | path cost from class start | Warrior to Avatar of Fire 16 points, Sorceress 25 (same on the 1.0 tree, 2026-12-11); Shadow to Embrace the Night 14 | plausible, not checked in game |
| 1.0 tree export (2026-12-11) | patch notes "Passive Skill Tree Changes" | new keystones present (Emergency Aid, Trarthan Ingenuity, Arcane Archery, Withering Disintegration, Indomitable Will, Embrace the Night); Dance with Death and the removed ascendancy nodes (Gore Spike, Inner Turmoil, ...) absent; all revealed Knight/Master at Arms/Assassin/Infiltrator notable names present | match |
| 1.0 body armour life T1 (2026-12-12) | +225-250 (1.0 notes "Item Changes") | `IncreasedLife13` +(225-250), mod level 80 | match |
| 1.0 Iron Rune on wand/staff | 25/40/50/60% (1.0 notes) | Lesser 25, normal 40, Greater 50, Perfect 60 | match |
| 1.0 spell levels on staff/wand/focus | prefixes (1.0 notes) | `GlobalSpellGemsLevel*Prefix*`, staff +4 at mod level 78 | match |
| 1.0 renames | Compound Fracture, Galvanic Rounds, Shockburst Shards, Projected Mirage (notes) | present; old names gone | match |
| 1.0 ammo mana cost | High Velocity Rounds 7 at 1, 53 at 20 (addendum) | 7 / 53 | match |
| 1.0 Galvanic Rounds damage | 30-190% at levels 1-20 (notes) | 30% at 1, 109% at 20 | **conflict**, logged in `known-gaps.md` |
| 1.0 shield classes | Tower Shields, Crest Shields, Targes (notes) | `TowerShield` 59, `CrestShield` 45, `Targe` 47 bases | match (after a `build.py` fix) |
| 1.0.0.2.8 rebuild (2026-12-13) | changelog `changelog/1.0.0.2.8.md` | mods, bases, currency, socketables, essences unchanged; Life T1 still +(225-250); gems: Decompose changed, Polar Sparks gained family/tier, Ember Fusillade and Spark (unique-granted) added; Galvanic Rounds unchanged, so its conflict stands | match, 1.0.0.2.4 checks still hold |
| 1.0.0.4 rebuild (2026-12-15) | 1.0.0b notes (`sources/patch-notes/1.0.0b.md`); changelog `changelog/1.0.0.4.md` | Viper's Bite gained a Mana cost; Festering Wounds 8 s (was 4); mods, bases, currency text, socketables, essences, actives and supports otherwise unchanged; Galvanic Rounds still 30-109% | match, earlier checks still hold |
| Support compatibility | Path of Building rule (CalcTools.lua) | Fork supports Fireball and Spark; projectile supports absent from melee | spot-checked |

Not yet validated in game: tree path costs, support compatibility edge cases (types added by other supports).
