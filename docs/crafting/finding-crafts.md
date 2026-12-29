---
verified_patch: 1.0.1 (method worked out 2026-12-28; Eric crafted and sold jewels found this way the same evening)
confidence: the steps are tested; every price is an asking price at one moment
sources: scripts/craft_scan.py, scripts/craft-scan.js, scripts/forging.py, sources/crafting/craft-scan.json, docs/crafting/profit-crafts.md
---
# Finding profitable crafts: the process

What made the Rage jewels work, and what to look for each time:

1. **A popular build uses the result** (hard rule, Eric 2026-12-28). See "Demand rule" below. No build, no craft, whatever
   the price gap.
2. **The outcome is fixed.** One cheap material adds a guaranteed modifier, and only junk can be lost.
3. **The base is plentiful** and cheap because it misses exactly that modifier.
4. **It sells.** Cheap crafts: finished ones leave the trade site within the hour. Big crafts may take days; that is fine
   for Eric as long as point 1 holds.

Drop an idea as soon as one of the four fails. Most ideas fail at 1 or 4, so check those before working out odds.

## Demand rule

Nothing guarantees a sale. This is the strictest test the public data allows, and every craft in a report must pass it:

- **Build:** name the build, as a weapon setup or ascendancy with at least 5% of the level 85+ characters on poe.ninja (about 12,000
  of 248,336 on 2026-12-28; the 5% line is our choice, not Eric's). From 2 to 5% it is marked "narrow". Under 2% it is dropped.
- **Slot:** at least half of that build wears a rare in the slot. If a unique fills it, there is no market (Greentusk is one
  hand of 94% of dual two-hand sword characters, a rare sword the other).
- **Modifiers:** each modifier that sets the price must fit what the build does. Check its damage types, crit or not, and
  weapon. Crit damage does not sell to builds that are 97% "No Crit".
- **Proof of sales:** cheap crafts, the 15 to 45 minute check. Big crafts (over about 1 divine in), remember the listings at
  the planned price and check again after one and two days with `tradeWatch`/`tradeGone`. None gone in two days = do not make it.
- **Way out:** for a big craft, write down what a failed one sells for, so the loss is known before starting.

Shares per weapon setup are in `docs/meta/README.md`. To read others: poe.ninja builds, click the setup under "Weapon
Configuration" and read items, damage types and crit.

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
   `craft_scan.py gone <file>`. 2 or more of 20 gone in 15 to 30 minutes is good. 0 of 20 means slow: skip a cheap craft, or make one. A big craft gets the one and two day check.
   Then look at a few finished ones on the site: does the price come from what the craft adds, or from another good modifier?
   `craft_scan.py links "<craft name>"` prints the search for buying and the one for comparing.
   **Proof that the build wears it:** open 7 to 10 top characters of the setup on poe.ninja and read their jewels. The page's
   React props of each item hold `explicitMods` and `craftedMods`. Keep names out of the notes, only count.
5. **Uniques:** `python3 -I scripts/forging.py profit`, then keep only uniques that at least 5% of characters wear.
   Check those with `tradeWatch` and `tradeGone` (`scripts/trade.js`).
6. **Report** at most three crafts: the build that wants it and its share, what to buy (exact filter), what to add, cost, list price, sales check. Put the rest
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

- Everything is in chaos (Eric, 2026-12-29: "convert profit to chaos, its easier to calculate").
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
| 2026-12-28 | Rage Rubies with Liquid Despair | Eric sold a few and recouped the costs: "it works", later "working quite well". 2026-12-29: "is great and still works" |
| 2026-12-29 | Ruby with Potent Liquid Ferocity | Lost 66 chaos: the emotion can also add "Effect of Suffixes" and take a good prefix. Before recommending a finisher, read **all** its results for that item, both sides |
