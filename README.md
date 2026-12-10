# poe2-data

Private Path of Exile 2 knowledge base: game data generated from mined sources, plus short guidance docs
for planning builds and crafts. Agents start at [CLAUDE.md](CLAUDE.md).

| Folder | Contents |
| --- | --- |
| `data/` | Generated data, one entity per line (`.jsonl`): tree, skills, supports, bases, mods, currency, uniques, prices |
| `indexes/` | Generated lookups: support compatibility, tag and type reverse indexes |
| `docs/` | Hand-written guidance: crafting, tree, skills, mechanics, uniques, trading, update workflow, known gaps |
| `sources/` | Patch notes, wiki extracts and download manifests |
| `scripts/` | `fetch.py`, `build.py`, `coe_weights.py`, `prices.py`, `diff.py`, `tree.py`, `odds.py`, `update.sh` |

Refresh everything: `scripts/update.sh "<League Name>"` (Python 3, no extra packages).

Sources: Grinding Gear Games tree export, RePoE fork (PoE2 and Path of Building exports), Path of Building PoE2,
poe2wiki.net and poe2db.tw (CC BY-NC-SA 3.0), Craft of Exile (weight estimates), poe.ninja (prices).
Game content belongs to Grinding Gear Games. For personal use.
