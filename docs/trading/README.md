---
verified_patch: 1.0 (Conquerors of Wraeclast snapshot from 2026-12-12); unique prices and trade-site steps added 2026-12-10
confidence: point-in-time prices; refresh before any decision. Trade-site API steps tested 2026-12-10 on Standard (Claude in Chrome, built-in browser)
sources: https://poe.ninja/poe2/economy, https://poe.ninja/docs/api, scripts/prices.py
---
# Trading and "is it worth it"

## Price snapshots

`python3 -I scripts/prices.py` (or `prices.py "<League Name>"`) writes two snapshots into `data/market/`:

| File | Holds | Fields |
| --- | --- | --- |
| `ninja-<league>.jsonl` | Exchange items: Currency, Fragments, Runes, Essences, SoulCores, Idols, Expedition, Delirium, Breach, Ritual (omens), UncutGems, LineageSupportGems, Abyss, Verisium (alloys, crests, ores), Forgemarks (irons, hides, golds, Bloodvials) | `category`, `name`, `divine_value`, `volume_divine`, `change_7d_pct` |
| `ninja-<league>-uniques.jsonl` | Unique items from public stash listings: UniqueWeapons, UniqueArmours, UniqueAccessories, UniqueJewels, UniqueFlasks, UniqueCharms, UniqueTablets, UniqueSanctumRelics | `category`, `name`, `base`, `corrupted`, `divine_value`, `listing_count`, `change_7d_pct` |

Each has a `.meta.json` with the time and the chaos/exalted per divine rates. With no argument (or `auto`) the
script asks poe.ninja which leagues it indexes and takes the first, which is the current challenge league while
one runs and Standard between leagues. A league with no data yet keeps the previous snapshot. Early-league
prices move fast: the daily routine refreshes them. The 1.0 league, Conquerors of Wraeclast, is indexed since
2026-12-12 (`ninja-conquerors-of-wraeclast*.jsonl`: 284 exchange rows, 190 unique rows on the first run).
`ninja-runes-of-aldur*.jsonl` is the last 0.5 league's end snapshot, kept for comparison.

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
(`https://www.pathofexile.com/trade2/search/poe2/<League>`). Cloud sessions cannot reach it (Cloudflare).

**Which browser: Claude in Chrome first** (Eric's choice, 2026-12-10). Use the Chrome extension (`claude-in-chrome`
tools) in a new tab of Claude's own tab group. It runs in Eric's real Chrome, so the site sees a normal browser
and passed without a bot check on 2026-12-10. The Claude app's built-in browser is the fallback; it passed in
the morning that day and got the Cloudflare check a few hours later. If a check shows up in either, Eric passes
it by hand; Claude never solves these checks. Never click a sign-in or permission page (for example a Steam
"Sign into Path of Exile" prompt): searches work without login, so leave the tab and tell Eric.

Standard: since the evening of 2026-12-10 poe.ninja indexes Standard and Hardcore exchange items (the Early
Access leagues left its list). `ninja-standard.jsonl` is the last snapshot (2026-12-11) and is no longer refreshed:
Eric does not play Standard, so `prices.py` skips permanent leagues unless named. Its uniques pages for Standard were
still empty, so unique and rare prices on Standard come from the trade site. The two sources disagree on the
divine rate: poe.ninja said 1,197 exalted per divine (low exalted volume, 176 divine in 7 days), trade-site
listings said about 100 to 300 exalted (`tradeRate` below), both 2026-12-10. Check `tradeRate` before a
currency trade on Standard.

**On-demand price check (tested 2026-12-10):**

1. Open the trade site in a Claude in Chrome tab (or the built-in browser), run the text of `scripts/trade.js`
   with the JavaScript tool, then call its functions in the same tool:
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

**Does it sell?** `await tradeWatch("name", league, query)` remembers the 20 cheapest listings;
`await tradeGone("name")` 15 minutes or more later counts those the site marks `gone: true`. That covers sold and withdrawn items, so
it is a hint. Use status `securable` (instant buyout), so sellers who log off do not look like sales. Do not compare two
search results instead: a search returns only about 50 ids and equal prices at the end shuffle.

**Found 2026-12-28:**

- The `id` in a search answer holds the whole query: `.../trade2/search/poe2/<League>/<id>` opens the same search.
- Instant buyout charges the buyer a gold fee (about 12,000 gold for a 1 chaos jewel).
- `explicit.stat_<n>` filters also match crafted, fractured and desecrated copies of a modifier; `crafted.stat_<n>` only
  crafted ones. Empty slots: `pseudo.pseudo_number_of_empty_prefix_mods` and `..._suffix_mods`.
- Search limits per address that day: 8 in 10 s, 15 in 60 s, 60 in 5 min, 600 in 3 h (response header
  `x-rate-limit-ip`). One page script call may run 45 s at most: about three searches with their waits.
- Junk rare jewels are mass-listed at 1 divine. Look at the cheapest 10 to 20 with the wanted modifiers and at listing age.

Quirks found 2026-12-10:

- Option-type stats (Mageblood's "Legacy of X" is `explicit.stat_264262054` with an `option` per legacy) return 0
  results as search filters. Search by name, fetch the cheapest online listings and filter their mods in the page.
- Ten fetches in a row with 1.5 s gaps got an HTML page instead of JSON, and the tab then moved to a sign-in page.
  Space fetches by 3 s or more. On 2026-12-28 more than 100 searches and fetches with 3 s gaps ran without a check;
  larger scans go through `scripts/craft-scan.js`, which paces itself.
- Cheapest listings include bait: "1 exalted -> 1 divine" sits next to "1400 exalted -> 1 divine" on the exchange.

Keep it to a few searches per question (the helper waits between search and fetch). The trade site
rate-limits per account and IP and can lock searches out for minutes after bursts. Never automate this in the
scheduled routine.

## Rules of thumb

- Value = `divine_value` x number used. Low `volume_divine` means the price is unreliable.
- A craft is worth it when (cost per attempt / chance per attempt) + base cost is below the buy price of the
  finished item. Chance per attempt: `scripts/odds.py`.
- Rare items are not in any snapshot; use the trade-site steps above.
- Never use prices as game data: an item being cheap says nothing about what it does.
