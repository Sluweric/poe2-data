---
verified_patch: 1.0.0 routine
confidence: procedure; adjust when sources move or get blocked
sources: docs/update-workflow.md, scheduled task "PoE2 daily data update"
---
# Daily update routine

A scheduled task runs this every morning (07:40 Europe/Amsterdam) in a fresh cloud session. It keeps the repo
in step with patches and hotfixes, refreshes prices, and tracks the current best currency farms. Follow
`CLAUDE.md` rules throughout: cite sources, mark estimates, never hand-edit `data/` or `indexes/`.

## 0. Start

- Work from the latest `main`. If an earlier "Daily update" PR is still open (check
  `gh api "repos/Sluweric/poe2-data/pulls?state=open"`), base your branch on its head so changes stack, and
  say in your PR that it supersedes that one. Do not close or merge anything.
- Read `VERSION`, `docs/known-gaps.md` and the newest file in `sources/patch-notes/`.

## 1. Patches and hotfixes

1. Find patch notes newer than the newest file in `sources/patch-notes/`:
   - WebSearch for "Path of Exile 2 patch notes" and "Path of Exile 2 hotfix" (last 7 days). The official
     source is the pathofexile.com forum, "Patch Notes" section for PoE2 (scripts get 403 there; WebFetch may work).
   - Mirror: `https://poe2db.tw/us/Version_<patch>` (e.g. `Version_1.0.0b`), reachable with curl.
2. Save each new patch or hotfix as `sources/patch-notes/<patch>.md`, same front matter as `1.0.0.md`
   (`source`, `fetched`, `license`). Keep the text verbatim.
3. For every change that touches a doc, edit that doc's 1.0 / patch section and bump `verified_patch`.
   Add or close rows in `docs/known-gaps.md` (for example the league reforging material, once published).

## 2. Data exports

1. Check whether new game data exists:
   - RePoE: `curl -s https://repoe-fork.github.io/poe2/` shows the game version at the top.
   - GGG tree export: `https://raw.githubusercontent.com/grindinggear/poe2-skilltree-export/master/` (data.json
     header / version).
2. If either is newer than `VERSION`, run `scripts/update.sh "<current league>"`, read the changelog it writes,
   run `python3 -I scripts/stale_docs.py`, and update the listed docs. Re-run the checks in
   `docs/validation.md` and record results there. Never hand-edit generated files.

## 3. Prices

Run `python3 -I scripts/prices.py "<current league>"` (1.0 league: "Conquerors of Wraeclast"; use "Standard"
until poe.ninja indexes it). If poe.ninja refuses, note it in the PR and move on.

## 4. Currency farms

Research the current best currency farming strategies and update `docs/farming/README.md`.

- Search (WebSearch, `extended` mode) for current-patch farming guides. Prefer, in order: official GGG posts;
  established guide sites with dated, patch-tagged pages (maxroll.gg, mobalytics.gg, poe-vault.com, poe2db);
  well-known content creators with numbers (YouTube or Twitch, with profit per hour shown); r/PathOfExile2 threads
  with data. Ignore currency-selling (RMT) sites, content farms and pages with no patch or date.
- Only keep a strategy if its source names the current patch or league, or is dated after the newest patch.
  Record the source URL, its date, the patch it claims, and the claimed profit (an estimate unless measured).
- Cross-check: the mechanics a farm relies on must still exist in the latest patch notes; prices it relies on
  should match `data/market/`. Flag disagreements instead of picking one.
- Move strategies that a patch nerfed or that no source has backed for 14 days to the "Retired" table.
- Add any newly found reliable source to the "References" list in `docs/farming/README.md`.

## 5. Finish

- If nothing changed, make no commit and no PR. End with a one-line summary.
- Otherwise commit (message starts with "Daily update YYYY-MM-DD"), push, and open a PR to `main` titled
  "Daily update YYYY-MM-DD: <main change>". PR body: what changed with sources, conflicts or gaps that need
  Eric's decision (also logged in `docs/known-gaps.md`), and anything that failed (blocked hosts, missing data).
- Add Sluweric as assignee and request his review (best effort).
