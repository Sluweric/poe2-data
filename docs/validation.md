---
verified_patch: 0.5.5.10
confidence: checks run on 2026-12-10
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
| Support compatibility | Path of Building rule (CalcTools.lua) | Fork supports Fireball and Spark; projectile supports absent from melee | spot-checked |

Not yet validated in game: tree path costs, support compatibility edge cases (types added by other supports).
