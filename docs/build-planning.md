---
verified_patch: 1.0 procedure (written 2026-12-10, before launch)
confidence: a procedure that strings together the repo's tools; each step's facts come from the doc it links
sources: docs/synergy.md, docs/skills/README.md, docs/tree/README.md, docs/pob.md, docs/crafting/methods.md, docs/uniques/README.md, docs/trading/README.md, docs/meta/README.md, docs/endgame/README.md, docs/my-characters.md
---
# Planning a build, step by step

The same order every time, so nothing is skipped. Each step names the tool and the doc that holds the facts.
Write the answer as a short plan with one line per step and cite files and ids (CLAUDE.md rules). The repo skill
`.claude/skills/plan-build/SKILL.md` runs this procedure.

## 0. Pin down the question

- Goal: league start, mapping, bossing, a specific skill or unique, or "improve my character".
- Budget (in divines) and whether trading is allowed (SSF changes steps 5 to 7).
- For an existing character, load it first: `docs/my-characters.md`, then `scripts/my_builds.py check <name>`.
  Set the main skill and combat config before reading any number (`docs/pob.md`, `--main` and `--config`), and
  follow "Reviewing a real character" there: `pob.py value`, `respec`, `swap`, `scripts/treemap.py`.
- Ask what each weapon set is for before judging its passives: PoB calculates with weapon set 1 only, so
  weapon set 2 nodes (and buffs from skills used there) read 0 even when they matter.
- Read `docs/known-gaps.md` and the newest file in `sources/patch-notes/`, and say which facts are pre-1.0.

## 1. Skill and how its damage scales

Start with `docs/scaling.md`: write the skill's damage equation (base, increased, more, extra damage, crit, enemy,
hits and uses per second), measure each layer, and invest in the smallest. Every later step serves that list.

- `grep '"name":"<Skill>"' data/skills/actives.jsonl`: `gem_tags`, `skill_types`, `weapon_restrictions`,
  stats at level 1 and 20. Check the 1.0 notes ("Skill Changes", "Support Gem Changes") for the skill.
- What players run with it: `docs/meta/README.md` (popularity, not power).
- Damage type, conversion and what scales it: `docs/mechanics/README.md`.
- For a real build, find the under-invested factor before looking at items: `scripts/pob.py weights`, then
  `supports` and `uniques` (`docs/pob.md`, "Finding what scales a skill").

## 2. Supports

- Legal supports: `indexes/support-compat.json` (`["<Skill>"]`). Shortlist by damage type and mechanics.
- Rank them with Path of Building: add each candidate in a test build and compare
  `python3 -I scripts/pob.py stats <build>`. A support's value depends on the rest of the build; re-rank after
  the tree and gear are set.

## 3. Class, ascendancy and start

- Start positions and shared starts: `docs/tree/README.md`. Ascendancy nodes: `data/tree/nodes.jsonl`
  (`ascendancy` field), plus the 1.0 notes "Ascendancy Changes".
- Synergies: `python3 -I scripts/synergy.py skill "<Skill>"` lists the mechanics the skill makes, spends or needs
  and the ascendancy nodes, keystones, uniques and supports on the other side; `synergy.py asc "<Ascendancy>"`
  does the same per ascendancy node. Derived links: confirm each with the game text and the 1.0 notes
  (`docs/synergy.md`).
- Rank classes for the skill: `python3 -I scripts/pob.py nodes <Class> "<Skill>"` for each candidate class
  (attack skills need `--weapon "<base>"`).

## 4. Passive tree

- `scripts/pob.py nodes` ranks single nodes; `scripts/tree.py path <Class> "<node>"` gives the cost.
- Pick keystones deliberately (`scripts/tree.py near <Class> 40` lists them), then defence nodes: life or ES
  and resistances come before more damage.
- Verify the set: `scripts/pob.py make <Class> "<Skill>" <level> <ids>` then `stats` with `+id`/`-id` to test
  swaps. Remember the PoB limits in `docs/pob.md` (no gear in bare mode, default pinnacle-boss enemy).
- Changing an existing tree: `scripts/pob.py respec <build> --refund <ids> --mode main|ws1|ws2` picks the
  replacements and checks orphans; `scripts/treemap.py <old> --to <new> --png map.png` draws what to refund
  (red) and take (green), numbered in respec order. Give Eric the PNG and the new PoB code.
- Benchmark before sending any tree: put the best public tree for the same skill (Mobalytics, Maxroll, poe.ninja;
  `docs/references.md` says how to read Mobalytics trees) into the same test build at the same point count and
  compare DPS, EHP, movement speed and attack speed. If it wins anywhere, find out why before sending ours.

### Campaign trees (levelling)

Eric wants the smoothest levelling: damage and quality of life (movement speed, moving while shooting, attack and
reload speed), not just DPS. Lesson from the Permafrost crossbow plan (2026-12-12): a campaign tree cut backwards
out of the endgame tree, tested at level 90 against a pinnacle boss, lost to a public tree by 24% damage at fewer
points, because every early point went towards far endgame nodes, near nodes that are only good while levelling
never showed up, and PoB gives speed nodes no value. Build campaign trees forwards instead:

1. Template build with campaign conditions: a levelling weapon and simple life/evasion pieces, the skills and
   supports of that stage, `--config enemyIsBoss=None` for packs (normal monsters have no resistances in PoB;
   `Boss` assumes 30% and shows what penetration is worth against act bosses), `conditionKilledRecently=true`.
2. Point budget per stage: level - 1 + 4 quest points per finished act (1.0: Acts 1-6, 24 in all); ascendancy
   points from the campaign trials only (Acts 2 and 3). Campaign rewards in detail: `docs/campaign.md` (PR 14).
3. `python3 -I scripts/levelling_tree.py <template> --stages "12:4:15,25:7:32:<asc ids>,..."` spends the whole
   campaign budget in one greedy run, scored per point on % DPS + 0.3 x % EHP + 2 x % movement speed + 0.5 x %
   movement speed while using the main skill (`pob.py respec --ms-weight/--move-use-weight`; the weights are a
   judgement call, tell Eric which you used). The pick order is the levelling order; each stage is a prefix of it,
   so every tree adds to the last. Attribute nodes go to the attribute the stage's gems need, the rest to the best.
4. During the campaign put every point in the main tree: a weapon set split costs the larger set's points, and
   main-tree nodes help both skills. Start the split at the endgame switch.
5. Check by hand what the scoring cannot see: nodes that only matter against bosses (penetration, rare/unique
   damage), a downside Eric dislikes (attack speed loss, e.g. Heavy Ammunition), attribute shortfalls the gear
   must cover. Then benchmark (above) at each stage.
6. Accept a respec at the endgame switch rather than forcing the campaign tree to be a subset of the endgame
   tree; give the refund count and a `treemap.py <campaign> --to <endgame>` map.
7. Numbered map in levelling order: `python3 -I scripts/treemap.py <empty build> --to <last stage>
   --order "$(cat <out>.order.txt)" --png map.png` (attribute picks are listed by name).

## 5. Uniques worth building around

- `data/uniques/uniques.jsonl`: search by `tags` and mod text for the skill's damage type and mechanics.
- How to get each one: `acquisition` field and `docs/uniques/README.md`. Price:
  `data/market/ninja-<league>-uniques.jsonl` (mind `listing_count`).

## 6. Gear targets

- Per slot: the base (`data/items/bases.jsonl`) and the mods to aim for (`data/mods/pools/<Item class>.json`,
  `data/mods/mods.jsonl`). Elemental resistances to their maximum (75% by default, glossary
  `MaximumResistances`) before more damage; the glossary entry `Resistances` says they drop as the campaign goes on.
- Spirit budget: persistent skills and auras must fit the build's Spirit (`stats` shows it; `value` lists
  each skill's reservation). PoB does not stop over-reservation, so a build can show buffs the game would not run.
- Upgrades for an existing character: price on the trade site (`scripts/trade.js`) and test with
  `scripts/pob.py swap`; rank by gain per divine.

## 7. Craft or buy

- Follow `docs/crafting/methods.md` step 0: price the finished item on the trade site
  (`docs/trading/README.md`), estimate the craft with `scripts/odds.py` and `data/market/`. Mark weights and prices
  as estimates.

## 8. Check the whole build

- Final numbers with `scripts/pob.py stats`: DPS, life, ES, EHP, resistances, Spirit. Flag uncapped elemental
  resistances and compare EHP and DPS with similar builds from `docs/meta/README.md` (poe.ninja shows both).
- Endgame plan (which maps, tablets, bosses): `docs/endgame/README.md`.
- Save Eric's build in `my-builds/` so later patches and hotfixes are checked against it.

## 9. Write it up

One line per step with the decision and its source; a "Not verified" list (PoB on the 0.5 tree, 1.0 values
from notes only, estimates); open conflicts logged in `docs/known-gaps.md` and asked to Eric.
