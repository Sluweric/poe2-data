---
name: find-crafts
description: Find Path of Exile 2 crafts that sell for more than they cost, with live trade-site prices and a sales check. Use when asked for profitable crafts, flips, ways to make currency by crafting, or whether a craft still pays.
---
# Find profitable crafts

Follow `docs/crafting/finding-crafts.md` from step 1 to step 7, in order. Read the checked list in
`docs/crafting/profit-crafts.md` first, so rejected ideas are not priced again unless a price in them moved a lot.

- Steps 3 and 4 need the trade site in Claude in Chrome. If Chrome is not connected, do steps 1, 2 and 5, say what is
  missing, and stop there: poe.ninja prices alone recommended uniques that nobody bought.
- Hard rule: every craft must pass the "Demand rule" there (a named build with at least 5% of characters). Slow sales are fine
  for big crafts, missing buyers are not.
- Write the process doc's checks into the answer: who wants it, why the result is fixed, what the base costs, how many sold.
- At most three crafts in the reply, cheapest first, each with the exact trade filter. Mark asking prices as asking prices.
- Never buy, sell, list or message anyone on the trade site.
- Save the scan (`data/market/craft-scan.jsonl`), the checked list and the log, run `scripts/check.py`, and open a pull request.
