---
name: plan-build
description: Plan or improve a Path of Exile 2 build with this repo's data and tools, in a fixed order. Use when asked to plan, theorycraft, compare or improve a build or character.
---
# Plan a PoE2 build

Follow `docs/build-planning.md` from step 0 to step 9, in order, and do not skip a step: say "not needed"
and why instead. Rules from `CLAUDE.md` apply throughout: look facts up in the repo, cite file and id, quote game
text, mark estimates (Craft of Exile weights, poe.ninja prices, Path of Building on the 0.5 tree), and log
conflicts in `docs/known-gaps.md` and ask Eric about them.

Mindset first: `docs/scaling.md`. Damage is a product of layers. Bonuses add inside a layer and multiply
between layers, so put the next investment in the layer with the best exchange rate. Look for interactions that
multiply a layer (flat stats under stacked increases, delivery multipliers, stat-to-damage converters, enemy
debuffs) before scanning items one by one. Say which layer each recommendation feeds. For the skill's mechanics
(charges, Infusions, ailments, Combo, Glory, ...) run `python3 -I scripts/synergy.py skill "<Skill>"` and
`asc "<Ascendancy>"` to find what makes, spends or pays off on them (`docs/synergy.md`); these links are derived
candidates, so quote the exact line and check the 1.0 notes before recommending one.

Before step 1:

1. Read `VERSION`, the "1.0" sections the steps point to, and `docs/known-gaps.md` (especially "Verify after
   the 1.0 release").
2. If Path of Building is needed (steps 2 to 4 and 8), set it up once: `bash pob/setup.sh`. If apt cannot find
   packages, run `sudo apt-get update` first.
3. For Eric's own character, get a PoB code (`docs/my-characters.md`) and run
   `python3 -I scripts/my_builds.py check <name>` before suggesting changes.

Levelling or league-start trees: follow "Campaign trees" in step 4 (build forwards with
`scripts/levelling_tree.py`, score speed as well as damage, benchmark against the best public tree at equal points)
instead of cutting stages out of the endgame tree.

Answer with one line per step (decision and source), then the open questions and a "Not verified" list. Keep the
full reasoning out of the reply unless Eric asks for it.
