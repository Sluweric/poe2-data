---
verified_patch: 1.0.1 (method worked out 2026-12-28; Eric crafted and sold jewels found this way the same evening)
confidence: the steps are tested; every price is an asking price at one moment
sources: scripts/craft_scan.py, scripts/craft-scan.js, scripts/forging.py, sources/crafting/craft-scan.json, docs/crafting/profit-crafts.md
---
# Finding profitable crafts: the process

What made the Rage jewels work, and what to look for each time:

1. **Many players want the result.** A big build uses it, not just a price gap on poe.ninja.
2. **The outcome is fixed.** One cheap material adds a guaranteed modifier, and only junk can be lost.
3. **The base is plentiful** and cheap because it misses exactly that modifier.
4. **It sells quickly.** Finished ones leave the trade site within the hour.

Drop an idea as soon as one of the four fails. Most ideas fail at 1 or 4, so check those before working out odds.

## The run (about 30 minutes, needs Eric's Chrome open)

1. **Refresh prices:** `python3 -I scripts/prices.py`. A finisher that lost half its price in a week is worth a new look:
   Liquid Despair had dropped 62% (`change_7d_pct` in `data/market/`).
2. **Read demand** on poe.ninja (Builds, current league, no filter): ascendancies, weapons, main skills, Items. If the top
   changed, add or edit a set in `sources/crafting/craft-scan.json` (`craft_scan.py sets` lists them). Update
   `docs/meta/README.md` when the last snapshot is over a week old.
3. **Scan jewels:** `python3 -I scripts/craft_scan.py plan <sets>` prints one call. In a Claude in Chrome tab on the trade
   site run the text of `scripts/craft-scan.js`, then that call. It works in the background, two searches per craft,
   about 45 crafts in 10 minutes.
   Read `craftRows()` when `left` is 0, save it to a file, then `craft_scan.py rank <file>`.
4. **Check sales:** 15 minutes or later, `await craftGone([...])` for the best five to eight keys (three per call, never while a scan runs), then
   `craft_scan.py gone <file>`. 2 or more of 20 gone in 15 to 30 minutes is good. 0 of 20 means slow: skip, or make one.
5. **Uniques:** `python3 -I scripts/forging.py profit`, then keep only uniques that at least 5% of characters wear.
   Check those with `tradeWatch` and `tradeGone` (`scripts/trade.js`).
6. **Report** at most three crafts: what to buy (exact filter), what to add, cost, list price, sales check. Put the rest
   in the checked list of `profit-crafts.md`, rejected ones too.
7. **Eric makes one of each** and says what sold and for how much. Real sales beat every number above: write them in the
   log below and move the craft up or down.

**Limits.** Eric's own searches and the scan share the site's limits. On an answer 429 stop, tell Eric that his searches may be
blocked too, and wait at least 30 minutes. Tell him when a scan starts and ends,
so he does not search heavily meanwhile. Do not slow the scan down instead: he asked for full speed (2026-12-28).

## When to run it

On request ("find crafts"), after a patch that touches crafting, or when a craft that worked stops selling. Margins shrink when others copy a
craft, so recheck a craft before a big batch: scan only its set. Never in a scheduled routine (rule in `docs/trading/README.md`).

## Reading the ranking

- Profit = 5th cheapest finished item minus 10%, minus the 3rd cheapest base, minus the material.
- Rank by **return** (profit divided by cost) on a small budget, by profit when time or gold is the limit. Each instant buyout
  costs gold (about 7,000 to 14,000 seen), so very small profits are not worth it.
- `age h` is the age of the 5th cheapest finished item. Hours are fine, days mean it sits.
- Few finished items listed (under 50) means a thin market. Thousands means competition: undercut and sell fast.
- Same price for all of the cheapest, often exactly 1 divine, is a dump tab, not a market.

## Where to look next

A new idea fits when it passes the four points. Guaranteed finishers to try, cheapest first: Liquid Emotions on jewels
(in the scan), forging uniques, Preserved bones with a lich omen on one open slot, Perfect Essences and alloys with a
Crystallisation omen (`profit-crafts.md` sections 3 and 4, not priced yet).

## Log of real results

| Date | Craft | Result |
| --- | --- | --- |
| 2026-12-28 | Rage Rubies with Liquid Despair | Eric sold a few and recouped the costs: "it works", later "working quite well" |
