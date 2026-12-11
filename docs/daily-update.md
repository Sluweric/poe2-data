---
verified_patch: 1.0.0 routine
confidence: procedure; adjust when sources move or get blocked
sources: docs/update-workflow.md, scheduled task "PoE2 daily data update"
---
# Daily update routine

A scheduled task runs this every morning (07:40 Europe/Amsterdam) in a fresh cloud session. During launch week
(2026-12-10 to 2026-12-18) a second task also runs it at 01:40, 13:40 and 19:40, so it runs every 6 hours. It keeps the repo
in step with patches and hotfixes, refreshes prices, and tracks the current best currency farms. Follow
`CLAUDE.md` rules throughout: cite sources, mark estimates, never hand-edit `data/` or `indexes/`.

## 0. Start

- All runs share one rolling branch, `daily-update`, and one open PR to `main` (Eric approved pushing to this
  branch; it is the only branch a run pushes to). If `origin/daily-update` exists, check it out and merge the
  latest `main` into it; otherwise create it from `main`.
- Read `VERSION`, `docs/known-gaps.md` and the newest file in `sources/patch-notes/`.
- Scripts and docs marked "(when it exists)" below arrive with other PRs; skip a step whose file is missing.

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
   `docs/validation.md` and record results there. Never hand-edit generated files. `update.sh` also rebuilds the
   synergy links: read the new lines in `python3 -I scripts/synergy.py queue` (`docs/synergy.md`).

## 3. Prices

Run `python3 -I scripts/prices.py` with no argument: it picks the current challenge league from poe.ninja and also
writes `data/market/ninja-<league>-uniques.jsonl`. Never refresh Standard or Hardcore prices (Eric, 2026-12-11: he
does not play them); the script skips them and writes nothing until the challenge league is indexed. If poe.ninja
refuses, note it in the run log and move on.

## 3b. Path of Building and Eric's builds

1. Run `python3 -I scripts/pob_check.py` (when it exists). Commit `sources/pob-state.json` if it changed.
2. After a new patch or hotfix in step 1, or when `pob_check.py` exits 10 or 20: run `bash pob/setup.sh`, then
   `python3 -I scripts/my_builds.py check`. Put any change to Eric's saved builds (`my-builds/`) in the run log.
   Changes under `my-builds/` block auto-merge on purpose, so Eric sees them. Exit 20 also means a rebuild
   (step 2) is due.

## 3c. Open 1.0 checks

Read the "Verify after the 1.0 release" table in `docs/known-gaps.md`. For each row the sources found today
can close (game, official notes, PoB 1.0, or the wiki citing the game), record the answer and source there,
fix the doc named in "Fix in", and list the closed rows in the run log. List rows still open in one line.

## 3d. Meta snapshot (weekly, and on league days 1, 3 and 7)

On Mondays and on league days 1, 3 and 7 (1.0 league starts 2026-12-11), refresh the snapshot in
`docs/meta/README.md` (when it exists) as that doc describes. It needs a browser (Claude in Chrome first, else the built-in
browser); if this session has neither, skip and say so in the run log.

## 4. Currency farms

Keep Eric informed about the strategies people currently rate as the best currency farms, in
`docs/farming/README.md`.

- Search (WebSearch, `extended` mode) for current farming guides and discussion: established guide sites
  (maxroll.gg, mobalytics.gg, poe-vault.com), well-known content creators, r/PathOfExile2. Skip currency-selling
  (RMT) sites and content farms.
- For each strategy: a short description, the source link, and whether it has been hotfixed (yes or no; if yes,
  which hotfix and one line on what changed). Check the hotfix against the patch notes from step 1.
- Add new strategies, update the hotfixed column, and remove a row only when no source mentions it any more.

## 5. Finish

- If nothing changed, make no commit. End with a one-line summary.
- Otherwise run `python3 -I scripts/check.py` (when it exists) and fix what it reports. Commit with a message
  starting "Daily update YYYY-MM-DD HH:MM", then push to `daily-update`.
- If an open PR from `daily-update` exists (`gh api "repos/Sluweric/poe2-data/pulls?state=open&head=Sluweric:daily-update"`),
  add a dated entry at the top of its body's "Run log" section. Otherwise open one titled "Daily update" with
  a "Run log" section. Each entry: what changed with sources, conflicts or gaps that need Eric's decision
  (also logged in `docs/known-gaps.md`), and anything that failed (blocked hosts, missing data).
- New PR only: assign Sluweric. An auto-merge workflow merges the PR when it touches only `data/market/` and
  `docs/farming/` and the check passes; anything else waits for Eric.
