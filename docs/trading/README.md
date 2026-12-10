---
verified_patch: 0.5.5 (market snapshot from the last 0.5 league); unique prices and trade-site steps added 2026-12-10
confidence: point-in-time prices; refresh before any decision. Trade-site steps are untested (see below)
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
(`https://www.pathofexile.com/trade2/search/poe2/<League>`). Cloud sessions cannot reach it (Cloudflare), and
the bot check blocks the Claude app's built-in browser too until a person passes it.

**One-time setup (Eric):** open the trade site in the Claude app's browser pane and pass the security check
there. The pane keeps its own profile, so later sessions should get through without it; if the check shows up
again, it has to be passed again by hand. Claude never solves these checks.

**On-demand price check (unverified until tested on the 1.0 league):**

1. Build the search in the trade site's own form in the browser pane (base or item class, the mods that matter
   with minimum values, `Listed: up to 3 days ago`, online sellers only), then read the result page as text.
2. Take the median of the first 10 to 20 listings, not the cheapest: the cheapest ones are often price-fixing
   bait or already sold.
3. Report: the search used, the listing count, the median and range, and the time of the check.

Keep it to a few searches per question. The trade site rate-limits per account and IP and can lock searches out
for minutes after bursts. Never automate this in the scheduled routine.

## Rules of thumb

- Value = `divine_value` x number used. Low `volume_divine` means the price is unreliable.
- A craft is worth it when (cost per attempt / chance per attempt) + base cost is below the buy price of the
  finished item. Chance per attempt: `scripts/odds.py`.
- Rare items are not in any snapshot; use the trade-site steps above.
- Never use prices as game data: an item being cheap says nothing about what it does.
