# poe2-data: agent guide

Local, versioned Path of Exile 2 game data plus short guidance docs, for planning builds and crafts.
Current data: see `VERSION` (1.0.1.2.2 since 2026-12-28, game patch 1.0.1: RePoE's export for gems, mods, bases, currency;
GGG's 1.0 tree export; Path of Building 0.28.1 for uniques). Patch notes up to 1.0.1 Hotfix 5 are in
`sources/patch-notes/`. **For uniques, and for any stat line that has no stat id, the patch notes override the data**
wherever they disagree. 23 uniques are still name-only. Each doc's "1.0" section lists the known differences.

## Rules

1. Look things up here before answering; never answer game facts from memory. PoE2 is not PoE1.
2. Cite the file and the id or name you used (e.g. `data/mods/mods.jsonl` `IncreasedLife13`).
3. Exact text beats paraphrase: mods, node stats and currency descriptions are game text.
4. Mark estimates as estimates: mod weights (Craft of Exile), prices (poe.ninja), anything in a doc with
   "verify" or "unverified".
5. If sources conflict or something is missing, say so and ask the user; log it in `docs/known-gaps.md`.
6. Never hand-edit `data/` or `indexes/`: change `scripts/` and rebuild.

## Where things are

| Topic | Start here | Data |
| --- | --- | --- |
| Crafting rules, currency, omens, methods | `docs/crafting/README.md` | `data/items/currency.jsonl`, `data/mods/`, `data/items/essences.jsonl`, `data/items/socketables.jsonl` |
| Crafts to sell for profit, with everything already checked | `docs/crafting/profit-crafts.md` | `data/items/unique-forging.jsonl`, `data/market/` |
| Bigger, riskier crafts for popular builds (two-essence swords and daggers, sanctified amulets, rings, boots, gloves), with odds and what to do on a miss | `docs/crafting/big-crafts.md` | `data/items/essences.jsonl`, `data/mods/` |
| Find new profitable crafts (the process, about 30 minutes) | `docs/crafting/finding-crafts.md` (skill: `.claude/skills/find-crafts/SKILL.md`) | `sources/crafting/craft-scan.json`, `data/market/craft-scan.jsonl` |
| Classes and ascendancies (incl. 1.0 Duelist, Shadow) | `docs/classes/README.md` | `data/tree/classes.json`, `data/tree/nodes.jsonl` (`ascendancy`) |
| Passive tree | `docs/tree/README.md` | `data/tree/nodes.jsonl`, `graph.json`, `classes.json` |
| Skills, supports, tags | `docs/skills/README.md` | `data/skills/*.jsonl` (per-level numbers: `gem_levels.jsonl`), `indexes/support-compat.json` |
| Damage, ailments, defences | `docs/mechanics/README.md` | `data/keywords.jsonl` (game glossary) |
| Uniques and how to get them | `docs/uniques/README.md` | `data/uniques/uniques.jsonl` |
| Prices (currency, uniques), rares via the trade site | `docs/trading/README.md` | `data/market/`, `scripts/trade.js` (Claude in Chrome, else built-in browser) |
| Endgame: Atlas, waystones, tablets, pinnacle bosses | `docs/endgame/README.md` | `data/mods/pools/Waystones.json`, `data/mods/pools/Tablet.json` |
| What strong players run (weekly meta) | `docs/meta/README.md` | |
| How a skill's damage scales (read first for any build question) | `docs/scaling.md` | |
| Synergies: what makes, spends or pays off on a mechanic (charges, Infusions, ailments, Combo, ...) | `docs/synergy.md` | `data/synergy/`, `sources/synergy/`, `sources/wiki/interactions.jsonl` |
| Plan a build step by step | `docs/build-planning.md` (skill: `.claude/skills/plan-build/SKILL.md`) | |
| Eric's own characters | `docs/my-characters.md` | `my-builds/` |
| Base items | | `data/items/bases.jsonl` |
| Data layout, keys, SQL database, coverage | `docs/data-model.md` | `scripts/db.py` (builds `db/poe2.sqlite`), `data/stats.jsonl` |
| Currency farming (current best) | `docs/farming/README.md` | `data/market/` |
| Path of Building checks (exact DPS/defence numbers) | `docs/pob.md` | `bash pob/setup.sh` once per machine |
| Update after a patch | `docs/update-workflow.md` | `scripts/update.sh` |
| Daily update routine | `docs/daily-update.md` | |
| What is missing or uncertain | `docs/known-gaps.md` | |
| Sources, URLs, access quirks | `docs/references.md` | `sources/manifest-*.json` |

## Tools (run from the repo root, Python 3, no dependencies)

```
python3 -I scripts/tree.py near <Class> <points>         # notables/keystones within N points
python3 -I scripts/tree.py path <Class> "<node>"          # cheapest path and cost
python3 -I scripts/tree.py find "<stat text>"             # nodes with a stat
python3 -I scripts/tree.py skill "<Skill>" [<Class> <pts>] # nodes that probably scale a skill (rough)
python3 -I scripts/pob.py nodes <Class> "<Skill>"          # exact: Path of Building ranks nodes for a skill
python3 -I scripts/pob.py nodes|stats "<PoB code>"         # best next nodes / stats of a real build
python3 -I scripts/pob.py --main "<Skill>" --config usePowerCharges=true stats "<code>"  # real main skill + combat config
python3 -I scripts/pob.py value|swap|respec "<code>" ...    # worth of each passive and item / test items / refund and re-pick
python3 -I scripts/pob.py weights|supports|uniques "<code>"  # what scales the main skill / best supports / drop-in uniques
python3 -I scripts/treemap.py "<code>" --to "<new code>" --png map.png  # draw what to refund and take
python3 -I scripts/odds.py "<base>" <ilvl> [--prefix|--suffix] [--min-level N] [--exclude G1,G2]
python3 -I scripts/finish.py "<base>" <ilvl> prefix|suffix --want "<text>" --buy <ex>  # best way to fill the last open mod, break-even price
python3 -I scripts/forging.py profit [--max-cost 40]        # unique upgrades at the Verisium Anvil, ranked by profit
python3 -I scripts/craft_scan.py plan <sets>|rank <file>|gone <file>|list  # price many jewel crafts on the trade site at once
python3 -I scripts/prices.py [auto|"<League>"]             # poe.ninja snapshot: exchange items and uniques
python3 -I scripts/my_builds.py check|next <name>          # Eric's saved builds: recalculate, best next nodes
python3 -I scripts/db.py sql "<SELECT ...>"                 # SQL over all data (tables: db.py tables; guide: docs/data-model.md)
python3 -I scripts/db.py scales "<Skill>"                  # stats that can scale a skill, by damage layer (PoB flags; rough)
python3 -I scripts/db.py links                             # broken links between tables + coverage per table
python3 -I scripts/synergy.py skill "<Skill>"              # mechanics a skill makes/spends/needs + nodes, uniques, supports on the other side
python3 -I scripts/synergy.py mechanic "<Mechanic>" | asc "<Ascendancy>" | queue   # by mechanic, by ascendancy, lines to research
python3 -I scripts/check.py [--base origin/main]           # sanity checks; run before every push (CI runs it too)
grep '"name":"Fireball"' data/skills/actives.jsonl        # JSONL: one entity per line, grep returns the whole record
python3 -I -c "import json;print(json.load(open('indexes/support-compat.json'))['Fireball'])"
```

## Data format

- `.jsonl` files hold one entity per line, sorted, so `grep` returns a full record and git diffs are per entity.
- Every file is generated by `scripts/build.py` from `raw/<patch>/` (gitignored; manifests with hashes in
  `sources/`). Text markup like `[Hit|Hits]` is cleaned to plain words.
- `tags` on tree nodes and uniques are derived from stat text by `scripts/common.py` (keyword match). Use them
  for searching, not as game truth.
- Game stat ids are the shared key: mods, gems and supports carry them from the export; tree nodes
  (`stat_values`) and uniques (`implicit_stats`, `explicit_stats`) get them by exact template match
  (`scripts/stattext.py`). `data/stats.jsonl` classifies each by damage layer, from Path of Building's own parser
  where it reads the stat (`class_source`). `pob_unread` marks node/unique lines PoB's math ignores. See
  `docs/data-model.md`.
- `db/poe2.sqlite` (gitignored) is built from `data/` by `scripts/db.py` and rebuilds itself when data changes.
