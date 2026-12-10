---
verified_patch: 0.5.5 (market snapshot from the last 0.5 league)
confidence: point-in-time prices; refresh before any decision
sources: https://poe.ninja/poe2/economy, scripts/prices.py
---
# Trading and "is it worth it"

## Price snapshots

`python3 -I scripts/prices.py "<League Name>"` writes `data/market/ninja-<league>.jsonl` (one line per item:
`category`, `name`, `divine_value`, `volume_divine`, `change_7d_pct`) and a `.meta.json` with the time and the
chaos/exalted per divine rates. The current snapshot is for the last 0.5 league (Runes of Aldur); switch to the
1.0 league ("Conquerors of Wraeclast") once poe.ninja indexes it. Early-league prices move fast: refresh daily.

Categories: Currency, Fragments, Runes, Essences, SoulCores, Idols, Expedition, Delirium, Breach, Ritual (omens),
UncutGems, LineageSupportGems, Abyss.

## Rules of thumb

- Value = `divine_value` x number used. Low `volume_divine` means the price is unreliable.
- A craft is worth it when (cost per attempt / chance per attempt) + base cost is below the buy price of the
  finished item. Chance per attempt: `scripts/odds.py`.
- Rare items and uniques are not in these exchange snapshots; check the official trade site for them.
- Never use prices as game data: an item being cheap says nothing about what it does.
