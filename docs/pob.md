---
verified_patch: PoB-PoE2 0.24.0 (dev 8909711, 2026-12-10), tree 0_5
confidence: tools tested on Frostbolt, Lightning Arrow (with bow), Raise Zombie and a saved test build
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

A PoB code is the string from PoB's Export (or pobb.in / poe.ninja builds "Copy PoB code"). Node ids are the
`id` in `data/tree/nodes.jsonl` (also printed by `scripts/tree.py`).

Example (Sorceress, Frostbolt, level 90, gem 20, no gear): Glaciation +44%, Heavy Ammunition +40% (Frostbolt is a
projectile), 405 nodes raise its damage, 11 lower it.

Character import status: the passive tree import is tested (synthetic character). Items, jewels and skills go
through PoB's own importer but have not been tested with a real API response yet. Getting the JSON needs Eric's
login (PoB on his PC has it); a cloud session cannot fetch it on its own.

## What the numbers mean, and their limits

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
- **Tree version follows PoB.** Until PoB ships the 1.0 tree (`tree_version` in the output), results are for the
  0.5 tree; 1.0 changes in `sources/patch-notes/1.0.0.md` are not reflected.
- PoB is a community model of the game. When PoB and the game disagree, the game wins; log it in
  `docs/known-gaps.md`.

## Files

- `pob/run.sh`: runs a Lua script inside PoB's `src/` with the right Lua paths; keeps only lines starting `@@`.
- `pob/node_power.lua`, `pob/build_stats.lua`, `pob/make_build.lua`: the Lua side. They use PoB's
  `HeadlessWrapper.lua`, `newBuild()`, `loadBuildFromXML()` and `build.calcsTab:GetMiscCalculator()`
  (the same calculator PoB uses for its tree hover tooltips).
- `pob/setup.sh`: installer.
