---
verified_patch: 0.5.5 (market snapshot from the last 0.5 league); unique prices and trade-site steps added 2026-12-10
confidence: point-in-time prices; refresh before any decision. Trade-site API steps tested 2026-12-10 on Standard (built-in browser)
sources: https://poe.ninja/poe2/economy, https://poe.ninja/docs/api, scripts/prices.py
---
# Trading and "is it worth it"

## Price snapshots

`python3 -I scripts/prices.py` (or `prices.py "<League Name>"`) writes two snapshots into `data/market/`:

| File | Holds | Fields |
| --- | --- | --- |
| `ninja-<league>.jsonl` | Exchange items: Currency, Fragments, Runes, Essences, SoulCores, Idols, Expedition, Delirium, Breach, Ritual (omens), UncutGems, LineageSupportGems, Abyss | `category`, `name`, `divine_value`, `volume_divine`, `change_7d_pct` |
| `ninja-<league>-uniques.jsonl` | Unique items from public stash listings: UniqueWeapons, UniqueArmours, UniqueAccessories, UniqueJewels, UniqueFlasks, UniqueCharms, UniqueTablets, UniqueSanctumRelics | `category`, `name`, `base`, `corrupted`, `divine_value`, `listing_count`, `change_7d_pct` |

Each has a `.meta.json` with the time and the chaos/exalted per divine rates. With no argument (or `auto`) the
script asks poe.ninja which leagues it indexes and takes the first, which is the current challenge league while
one runs and Standard between leagues. A league with no data yet keeps the previous snapshot. Early-league
prices move fast: the daily routine refreshes them.

poe.ninja only allows its economy endpoints for third-party use; the builds and character data on the site are
internal (https://poe.ninja/docs/api). The script stays on the documented endpoints and makes about 20 requests
per run; poe.ninja refreshes PoE2 prices about hourly, so more frequent runs gain nothing.

### Reading unique prices

- A unique can appear more than once: different variants, or `corrupted: true`. Compare like with like.
- **`listing_count` below about 20 means the price is unreliable.** The end-of-league snapshot for Runes of
  Aldur shows Redbeak and Bluetongue at 6,628 divine on 12 listings each: that is price-fixing or stale listings,
  not a market price.
- These are prices for the cheapest typical roll. A unique with a high roll or a good corruption sells for more;
  check those on the trade site.

## Rares and anything poe.ninja does not list: the trade site

Rare items, specific unique rolls and anything else player-priced need the official trade site
(`https://www.pathofexile.com/trade2/search/poe2/<League>`). Cloud sessions cannot reach it (Cloudflare). The
Claude app's built-in browser can: on 2026-12-10 (Standard) it first needed no login and showed no bot check,
but a few hours later the same pane got the Cloudflare check again. If a
check does show up, Eric passes it by hand once; Claude never solves these checks.

poe.ninja does not index Standard, so for a Standard character the trade site is the only price source,
currency included (`tradeRate` below; a divine was about 100 to 300 exalted on Standard on 2026-12-10).

**On-demand price check (tested 2026-12-10):**

1. Open the trade site in the browser pane, run the text of `scripts/trade.js` with the pane's JavaScript tool,
   then call its functions in the same tool:
   - `await tradeStats(/Spirit$/)`: stat ids for filters (the trade site's own ids, e.g. `explicit.stat_...`).
   - `await tradeSearch("Standard", query, 10)`: the official search API (POST `/api/trade2/search/...`, then
     GET `/api/trade2/fetch/...`), returns price, base, item level and all mods as plain text.
   - `await tradeRate("Standard", "exalted", "divine")`: currency exchange offers.
   The file's header shows a query example (category, stat filters with minimums, online only, cheapest first).
2. Filter for what the build must keep, not only for the upgrade: resistances and attributes the slot gives now
   (`pob.py value` shows what the slot is worth). Otherwise the cheapest hit breaks resistances.
3. Take the median of the first 10 listings, not the cheapest: the cheapest ones are often price-fixing bait or
   already sold.
4. Test the real gain: paste the item text (`mods` from `tradeSearch`, with the base name on the second line)
   into an items file and run `python3 -I scripts/pob.py swap <build> <items file>` (`docs/pob.md`).
5. Report: the search used, the listing count, the median and range, the PoB gain, and the time of the check.

Keep it to a few searches per question (the helper waits between search and fetch). The trade site
rate-limits per account and IP and can lock searches out for minutes after bursts. Never automate this in the
scheduled routine.

## Rules of thumb

- Value = `divine_value` x number used. Low `volume_divine` means the price is unreliable.
- A craft is worth it when (cost per attempt / chance per attempt) + base cost is below the buy price of the
  finished item. Chance per attempt: `scripts/odds.py`.
- Rare items are not in any snapshot; use the trade-site steps above.
- Never use prices as game data: an item being cheap says nothing about what it does.
