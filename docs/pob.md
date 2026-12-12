---
verified_patch: PoB-PoE2 0.25.0 (release 9a094f8, 2026-12-11; dev 63297b1 checked 2026-12-12), tree 1_0, repo data 1.0.0.2.4
confidence: tools tested on Frostbolt, Lightning Arrow (with bow), Raise Zombie, a saved test build and a real level 94 character (value, swap, respec, --main, --config, weapon sets)
sources: github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2 (dev), pob/*.lua, scripts/pob.py
---
# Path of Building (headless): exact numbers from the command line

Path of Building PoE2 (PoB) is the community damage and defence calculator. `scripts/pob.py` runs its Lua code
without the GUI, so an agent can check "does this node / skill / change actually help, and by how much?" with
PoB's own math instead of guessing.

## Setup (once per machine or cloud session, about 1-2 minutes)

```
bash pob/setup.sh            # installs into ~/.poe2-pob; re-run to update PoB to the latest dev commit
```

It clones PoB-PoE2 (dev branch) and SimpleGraphic, builds LuaJIT at the exact commit PoB pins (read from
SimpleGraphic's vcpkg port; Ubuntu's `luajit` package is too old for PoB's syntax), and installs the `luautf8` rock.
Linux only. On Windows, use WSL or the normal PoB app. A cloud session always gets the latest dev PoB this way,
so a local Windows copy of PoB is not needed for these tools.

Override paths with `POB_HOME`, or `POB_DIR` plus `LUAJIT`.

## Is PoB up to date?

`python3 -I scripts/pob_check.py` compares PoB's GitHub (dev commit, released version from the master branch, newest passive tree
in `GameVersions.lua`) with `sources/pob-state.json` and with the tree our data was built from. Exit code 0 =
nothing new, 10 = new commit or release (re-run `pob/setup.sh`, or pass `--update`), 20 = PoB has a newer tree
than our data (the 1.0 signal: run `scripts/update.sh`, re-run setup, recheck docs). Commit `sources/pob-state.json`
after a check so the next run compares against it.

## Commands

| Command | Answers |
| --- | --- |
| `python3 -I scripts/pob.py nodes <Class> "<Skill>" [--asc X] [--weapon "<base>"] [--level 90] [--gem 20]` | Which passive nodes affect this skill, and by how much (% damage), plus life/ES per node. Bare character, no gear. |
| `python3 -I scripts/pob.py nodes <PoB code or build.xml> [--by path\|node]` | Best next nodes for an existing build: points to reach each one and % damage per point (`--by path`, default). |
| `python3 -I scripts/pob.py stats <PoB code or build.xml> [+nodeId ...] [-nodeId ...]` | A build's DPS, hit, crit, life, ES, resistances, EHP; with node ids, the same after adding/removing them. |
| `python3 -I scripts/pob.py import <character.json> [--code]` | A PoB build from the official character API JSON (`GET https://api.pathofexile.com/character/poe2/<name>`, OAuth; the same response PoB's Import tab downloads). Feed the result to `stats` or `nodes`. |
| `python3 -I scripts/pob.py make <Class> "<Skill>" <level> <nodeId,...> > build.xml` | A bare test build with those nodes (and the paths to them) allocated, to feed into `stats` or `nodes`. |
| `python3 -I scripts/pob.py value <build> [--top 25]` | What each part of a real build is worth: every allocated passive (DPS/EHP lost without it, main tree or weapon set, leaf or path node), every item slot, Spirit reserved per skill (warns when over-reserved), points spent, attribute requirements. |
| `python3 -I scripts/pob.py swap <build> <items.txt>` | DPS, EHP, life, ES, Spirit with each candidate item in its slot; flags resistances that drop below cap and attributes below requirements. File format in `pob/build_value.lua` (SLOT/LABEL lines, then the item text, blocks split by `====`). |
| `python3 -I scripts/pob.py respec <build> [--refund id,..] [--points N] [--ehp-weight W] [--ms-weight M] [--move-use-weight U] [--mode main\|ws1\|ws2] [--out new.xml]` | Refund nodes, spend points greedily on the best paths (W, M, U = how much 1% EHP, 1% movement speed and 1% movement speed while using the main skill are worth against 1% DPS; PoB's DPS ignores speed), reload the result to verify it, print its PoB code. Warns about nodes a refund cuts off. |
| `python3 -I scripts/levelling_tree.py <template> --stages "<level>:<gem>:<points>[:<asc ids>],..."` | Campaign trees built forwards: one greedy run over the whole campaign budget, split into one tree per stage (each adds to the last), attribute picks for gem requirements, a stage table and the levelling order for `treemap.py --order`. Method: `docs/build-planning.md` "Campaign trees". |
| `python3 -I scripts/pob.py weights <build> [--try "line\|line"]` | What the main skill's damage is built from (increased, more and base totals with sources) and the gain from one more generic modifier of each kind: which factor is under-invested. |
| `python3 -I scripts/pob.py supports <build> [--all]` | Every support gem in place of the main skill's weakest support (`--all`: every slot, ~9 minutes). |
| `python3 -I scripts/pob.py uniques <build>` | Every unique in PoB's list, one at a time in each matching slot (median rolls), with resistance and attribute warnings. |
| `python3 -I scripts/treemap.py <build> --to <new build> [--order id,..] [--png out.png]` | A map of a tree change: refunds red, new nodes green (numbered, names listed at the side, attribute picks by name; `--order` numbers them in levelling order), main tree gold, weapon set 1 blue, weapon set 2 purple. Uses each build's active tree. Attach the PNG for Eric. |

Every command that takes a build also takes `--main "<Skill>"` (make that the main skill; a gem inside a meta
gem such as Hollow Form works) and `--config name=value,...` (set Configuration inputs). Exported builds keep
whatever main skill was selected in PoB, which is often not the one being asked about: check `main_skill` in the
output first.

Common `--config` inputs (full list: `Modules/ConfigOptions.lua` in PoB): `usePowerCharges`, `useFrenzyCharges`,
`useEnduranceCharges`, `conditionCritRecently`, `conditionFullLife`, `conditionLowLife`, `conditionEnemyDazed`,
`conditionEnemyCursed`, `conditionEnemyBlinded`, `conditionEnemyFrozen`, `conditionGainedPowerChargeRecently`,
`multiplierCombo=<n>`. Turn on what the character really has in combat; for a charge-and-crit build PoB's
defaults showed about half the DPS (11.8k against 27.2k on the test character).

## Reviewing a real character (gear and tree)

1. Get the PoB code (`docs/my-characters.md`), save it with `scripts/my_builds.py add`.
2. `pob.py stats <code> --main "<Skill>" --config ...` until `main_skill` and the combat conditions are right;
   save that version (it is what later checks compare against).
3. `pob.py value`: read the Spirit and requirement lines first, then the weakest passives and the item slots.
4. Tree: test refunds with `pob.py respec` (`--mode` = the set the refunded nodes are in), draw the result with
   `scripts/treemap.py --to`, and give Eric the PNG plus the PoB code to import.
5. Gear: price candidates on the trade site (`docs/trading/README.md`, `scripts/trade.js`), paste them into an
   items file and run `pob.py swap`. A swap that loses resistance or attributes needs that stat replaced elsewhere.

## Finding what scales a skill (combos worth working towards)

Work top-down before scanning items: first find which damage factor is under-invested, then look for pieces that
push it. The mindset behind these steps is in `docs/scaling.md`. Tested on a Whirling Assault / Hollow Form character on 2026-12-10.

1. `pob.py weights <build>`: what the main skill's damage is made of and what one more generic modifier of each
   kind adds. A factor with a big increased total on a small base pays most per flat point. Example: 360% increased
   Critical Damage Bonus on the base 100% made "+20% to Critical Damage Bonus" worth +13.7%, while "10% increased
   Damage" was worth +2.7%. Add your own lines with `--try "line|line"`.
2. `pob.py supports <build>`: every support gem in place of the weakest one (`--all` tries every slot, ~9 minutes).
   Read each top gem's text and the newest patch notes: PoB assumes combo, distance to you, "empowered" and
   similar conditions that a skill used by images, totems or minions may never meet.
3. `pob.py uniques <build>`: every unique, one at a time per slot. It finds drop-in upgrades only; a unique that
   needs a tree or gear change to work does not show.
4. Search for sources of the under-invested factor across the data: `data/mods/mods.jsonl` (`text`),
   `data/mods/pools/<item class>.json`, `data/uniques/uniques.jsonl`, `data/items/socketables.jsonl`,
   `data/tree/nodes.jsonl` (notables and keystones).
5. Test the best pieces together (`pob.py swap` for items; a support or item at a time compounds), then check each
   against `sources/patch-notes/` before recommending it.

Items with chosen rolls: PoB builds a unique from its own list with median rolls. Variant uniques (Mageblood's Mage's
Legacies, Megalomaniac) need the variant lines set; PoB applies Mageblood's legacies once each, scaled up by every
duplicate. A whole-tree change (a patch removing a stat from the tree) can be estimated with a negative custom
modifier: write it as "187% reduced ...", because "-187% increased ..." does not parse, and set Custom Modifiers
after the build has finished loading (one `OnFrame`), or loading overwrites it.

### Weapon sets: read this before calling any passive useless

PoE2 lets passives be allocated per weapon set (the glossary entry `WeaponSetPassiveSkillPoints` in
`data/keywords.jsonl`). In a PoB build they are the `<WeaponSet1>` and `<WeaponSet2>` lists in the XML;
`pob.py value` marks each node `main`, `ws1` or `ws2`.

- **PoB calculates with weapon set 1 active.** Weapon set 2 passives always read 0, even when they matter (on
  the test character they stretched the buff duration of a skill used from weapon set 2).
- **Point cost:** PoB counts main-tree nodes plus the larger of the two weapon sets (`Modules/Build.lua`:
  `normalPassives = used - min(ws1, ws2)`), with at most `maxWeaponSets` (24 on 0.5, the quest points) per set.
  So refunding weapon set points does not free main-tree points.
- **Pathing:** main-tree nodes cannot path through weapon set nodes, and weapon set nodes cannot path through the
  other set (`PassiveSpec.lua` `CanPathThroughAllocMode`). `pob.py respec --mode` follows these rules.
- Ask Eric what a weapon set is for before suggesting changes to it.

A PoB code is the string from PoB's Export (or pobb.in / poe.ninja builds "Copy PoB code"). Node ids are the
`id` in `data/tree/nodes.jsonl` (also printed by `scripts/tree.py`).

Example (Sorceress, Frostbolt, level 90, gem 20, no gear): Glaciation +44%, Heavy Ammunition +40% (Frostbolt is a
projectile), 405 nodes raise its damage, 11 lower it.

Character import status: the passive tree import is tested (synthetic character). Items, jewels and skills go
through PoB's own importer but have not been tested with a real API response yet. Getting the JSON needs Eric's
login (PoB on his PC has it); a cloud session cannot fetch it on its own.

## What the numbers mean, and their limits

- **Some skills show damage per use, not per second.** Skills flagged "show average damage instead of DPS" (Whirling Assault, and so the Hollow Form images that use it) report the average damage of one use as their DPS. Compare them only with each other; uses per second are not in the number.

- **Bare-character mode is relative to a character with no gear.** Percentages are inflated compared to a geared
  build (one "20% increased" node is worth more when you have little else). Use it to see *which* nodes matter;
  use build mode for *how much* on a real character.
- **Attack skills need a weapon:** pass `--weapon` with a plain base name from `data/items/bases.jsonl`
  (e.g. `"Gemini Bow"`). Without one, attack DPS is 0 and nothing is ranked.
- **PoB's default configuration applies.** Enemy = Pinnacle boss (so "against Rare or Unique" and penetration
  count), "Hit Recently" is assumed when the main skill hits, other conditions are off. Conditional nodes can show
  as better or worse than in play. Build mode uses the build's own Configuration tab.
- **DPS used:** PoB's FullDPS, else CombinedDPS, else TotalDPS, else minion DPS. Damage over time from ailments is
  included in CombinedDPS where PoB models it.
- **Node scan adds one node at a time** (or one path in build mode). Synergies between two new nodes are not shown;
  test a set with `stats +id +id`.
- **Attribute nodes** ("+5 to any Attribute") default to Strength in a new PoB build.
- **Tree version follows PoB.** PoB has the 1.0 tree since 2026-12-11 (dev 93a87a3; release 0.25.0 "1.0 Updates",
  commit 9a094f8; `tree_version` 1_0 in the output; `bash pob/setup.sh` fetches it). PoB 0.25.0 still carries 0.5
  game data: no new 1.0 uniques or supports (for example Ako's Answer, Sin's Lament), quest rewards still list the
  Interludes. For 1.0 skill and item changes, check `sources/patch-notes/1.0.0.md`. Checked 2026-12-12 at dev
  63297b1: still no 1.0 uniques (no Pledge of Absolution or Molten Tenet), though dev added some 1.0 mechanics
  (Guard, Decay, Prospero's Coins). The repo's own gem and mod data is 1.0 since that day; PoB's is not.
- **Zero is not useless.** A node or item that reads 0 can be: an attribute needed for a requirement, attack
  speed under a meta skill (Hollow Form, see `docs/known-gaps.md`), a weapon set 2 passive, mana sustain, curse
  or ailment protection, or a condition switched off in Configuration. Check those before suggesting a refund.
- **Buffs from other skills** are only counted where PoB models them; Rend's lightning buff is not applied to
  other skills, for example.
- **Spirit:** PoB lets a build reserve more Spirit than it has. `pob.py value` warns; ask which skills are really on.
- PoB is a community model of the game. When PoB and the game disagree, the game wins; log it in
  `docs/known-gaps.md`.

## Files

- `pob/run.sh`: runs a Lua script inside PoB's `src/` with the right Lua paths; keeps only lines starting `@@`.
- `pob/node_power.lua`, `pob/build_stats.lua`, `pob/make_build.lua`, `pob/build_value.lua` (value, swap),
  `pob/respec.lua`, `pob/build_scan.lua` (weights, supports, uniques): the Lua side. They use PoB's
  `HeadlessWrapper.lua`, `newBuild()`, `loadBuildFromXML()` and `build.calcsTab:GetMiscCalculator()`
  (the same calculator PoB uses for its tree hover tooltips).
- `pob/setup.sh`: installer.
