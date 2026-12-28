---
verified_patch: 1.0.0.4 data + 1.0.0 patch notes, hotfixes 1-9, 1.0.0b and the 1.0.0b hotfix
confidence: data and compatibility logic from game files and Path of Building; gem rules marked where unverified
sources: data/skills/*, indexes/support-compat.json, raw pob-src/Modules/CalcTools.lua
---
# Skills, supports and tags

## Files

| File | Holds |
| --- | --- |
| `data/skills/actives.jsonl` | Active and spirit (persistent) gems: `gem_tags`, `skill_types`, `minion_types`, `weapon_restrictions`, `levels` (stat lines at level 1 and 20 per stat set), `stat_sets` (crit chance, attack damage %, constant stats), `granted_skills` |
| `data/skills/gem_levels.jsonl` | One line per gem level (1-40, every granted skill): `level_req`, `costs`, `cooldown`, `reservations`, and each stat set's stat ids with numbers (base damage etc.). SQL: `gem_level_stats` view in `docs/data-model.md` |
| `data/skills/gem_level_requirements.json` | Gem level -> character level needed (shared table, from Path of Building) |
| `data/skills/supports.jsonl` | Support gems: `allowed_types`, `excluded_types`, `added_types`, `effects` (text), `effect_stats` (stat ids and values), `tier`, `family`, `lineage` |
| `indexes/support-compat.json` | Active gem name -> every support that can legally support it |
| `indexes/skill-type-to-actives.json`, `indexes/gem-tag-to-gems.json` | Reverse lookups |
| `data/skills/excluded_gems.json` | Gems in the files that players cannot obtain (placeholders, monster skills) |

Only gems that Path of Building lists as obtainable are kept: 370 active, 29 spirit, 567 support in 0.5.5.

## What scales a skill (tree, supports, gear)

- Nodes: `python3 -I scripts/pob.py nodes <Class> "<Skill>"` ranks every passive node by its effect on that skill
  with Path of Building's math (`docs/pob.md`). `scripts/tree.py skill "<Skill>"` is the rough, no-setup version.
- Supports: `indexes/support-compat.json` lists what can support it; to see how much a support adds, add the
  support to a build in PoB and compare with `scripts/pob.py stats`.

## Two kinds of tags: do not mix them up

- **Gem tags** (`gem_tags`, e.g. Spell, AoE, Projectile, Fire) are what the tooltip shows. Good for reading.
- **Skill types** (`skill_types`, e.g. `Spell`, `Projectile`, `ProjectilesFromUser`, `Area`, `Triggerable`,
  `Totemable`) decide support compatibility and many "skills of type X" effects. Always reason with these.

## Support compatibility rule (from Path of Building)

1. If the support's `excluded_types` expression matches the skill's types, it cannot support it.
2. Otherwise, if `allowed_types` is empty, it can; if not, the expression must match the skill's types
   (minion types also count here).
3. Expressions are reverse Polish: plain type names push "skill has this type"; `AND`, `OR`, `NOT` combine the
   values on the stack; the result is true if any value left is true.

Limits of the index: it uses the skill's own types only. Types added by other supports (`added_types`, e.g. a
skill becoming a trap or totem) can open or block further supports; re-check by hand for those combinations.
Meta gems (Cast on X, etc.) socket other skills; check the meta gem's own rules in its record.

## Gem system basics (PoE2)

- Skills come from **uncut skill gems**: the uncut gem's level sets the gem level; you choose which skill.
  `crafting_level` and `crafting_types` show when and under which category a gem can be cut.
- Supports come from uncut support gems by **tier** (`tier` field, 1-5; tier 0 are special/lineage).
  Higher tiers of a family (e.g. "II", "III") replace lower ones.
- Each skill gem starts with 2 support sockets; Lesser/Greater/Perfect Jeweller's Orbs set 3/4/5.
- Spirit gems (`gem_type: spirit`) reserve Spirit while active; Spirit comes from quests, body armour,
  sceptres and some nodes/mods.
- Attribute requirements scale with gem level and `requirement_weights`.
- Unverified in data: the rule that each support gem can be socketed only once across all your skills.
  Confirm in game before relying on duplicates.
- 1.0: the Hooded One turns skill/support gems back into uncut gems of the same type and level for gold.

## 1.0 changes to keep in mind

- Total Attack Time replaced by Added Attack Time on affected skills, so they scale with attack speed.
- Combo falls off after a fixed 6 seconds. Dual wielding: both-weapon hits use average attack speed.
- Volatility removed (its supports are deleted). New keywords: Decay (chaos debuff), Opening Blows
  (target above a life threshold), Necrotic Poison (does not count toward the poison limit).
- Hazards only trigger and tick while armed. Freeze and Pin can be consumed several times by rarity.
- Many numeric changes to skills and supports: see "Skill Changes" and "Support Gem Changes" in
  `sources/patch-notes/1.0.0.md` (search the gem name). The gem data is 1.0 since 2026-12-12, including the new
  Duelist and Shadow skills (`pob_listed: false` marks gems Path of Building does not list yet).
- GGG addendum (section "Updates for 11/12/26 (NZT)" at the end of `sources/patch-notes/1.0.0.md`, fetched
  2026-12-11): Rupture support renamed
  **Compound Fracture**; new mana costs for 15 crossbow ammo skills (e.g. High Velocity Rounds 7 at level 1,
  53 at 20); Armour Explosion now 40-145% Attack Damage at levels 1-20. The main "Support Gem Changes" list
  still says 75-365%; the addendum is later, so it wins. The 1.0 data confirms the rename and the ammo costs
  (High Velocity Rounds 7 / 53 mana); the Armour Explosion numbers live in its triggered skill (not checked).
- Hotfixes (summaries in `sources/patch-notes/1.0.0-hotfix-*.md`): Hotfix 3 (2026-12-12) fixed Earthquake
  Aftershocks dealing no damage and Ravenous Swarm disabling itself. Hotfix 4 (2026-12-12): **Shroud temporarily
  cannot kill enemies with Hits and cannot inflict damaging ailments** (until GGG changes it again).
- 1.0.0b (2026-12-14, `sources/patch-notes/1.0.0b.md`, GGG's text via poe2db; Hotfix 9 the same day carried the
  first two lines):
  - **Returning Projectiles copied from Blazing Vortex or Tornado Shot Tornados now deal no damage**; GGG says a
    later restart patch will adjust this again.
  - **Forge Hammer's fissure aftershocks** used the initial hit's damage and skipped the aftershock damage penalty,
    so they dealt "many times more damage than intended"; fixed (a large nerf in practice).
  - Fragmentation Rounds could cause more Freeze consumption explosions than intended; fixed.
  - Viper's Bite had no Mana cost; fixed (the 1.0.0.4 data now has a cost, `gem_levels.jsonl` `SkillGemVipersBite`).
  - Break Posture Support was deleted when changing areas; Ravenous Swarm stopped attacking with +level of gems on the
    weapon; Ready Stance benefits could be lost when using Parry right away. All fixed.
  - Festering Wounds (from extracting Impale on Poisoned enemies) now last 8 seconds (was 4); the 1.0.0.4 glossary
    agrees (`data/keywords.jsonl` `FesteringWounds`).
- 1.0.0b Hotfix (2026-12-15, `sources/patch-notes/1.0.0b-hotfix-1.md`, mirror text): client crash fixes for
  Eviscerate. No balance change to skills.
- Conflict, logged in `docs/known-gaps.md`: Galvanic Rounds notes say 30-190% at levels 1-20, the 1.0 data says 30-109%.
