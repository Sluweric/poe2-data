---
verified_patch: 0.5 (Runes of Aldur end-of-league baseline, read 2026-12-10)
confidence: ladder popularity from poe.ninja; popularity is not power. Numbers are poe.ninja's, rounded as shown there
sources: https://poe.ninja/poe2/builds, https://poe.ninja/docs/api
---
# What strong players run (weekly meta snapshot)

A weekly summary of poe.ninja's PoE2 builds ladder: which ascendancies, main skills, keystones and anoints the
tracked characters use. Use it to see what is proven, then check any idea with Path of Building
(`docs/pob.md`) and the plan-a-build steps (`docs/build-planning.md`).

## How to update (weekly, and on day 1, 3 and 7 of a new league)

poe.ninja's builds data is internal and not offered for scripts (https://poe.ninja/docs/api), and the page only
renders in a real browser. So this is read by hand, like a person would, in the Claude app's built-in browser:

1. Open `https://poe.ninja/poe2/builds` and pick the current league (softcore trade league, e.g. the URL
   `https://poe.ninja/poe2/builds/runesofaldur`). Do not accept the cookie banner.
2. Read the page text. The left column lists, in order: ascendancy shares, ITEMS, MAIN SKILLS, SPIRIT SKILLS,
   MAIN SKILL TRAITS, PASSIVES (keystones), ALL SKILLS (supports), ANOINTED PASSIVES, WEAPON CONFIGURATION.
3. Add a new snapshot section at the top of "Snapshots" below with the date, league, character count and the
   top entries, and keep the previous snapshot underneath so the change is visible. Drop snapshots older than
   the last four.
4. To study one build: click a character, use "Copy PoB code" or the Path of Building export on its page, and run
   `python3 -I scripts/pob.py stats "<code>"`.

If the built-in browser is not available (Eric's computer offline), skip this and say so in the update PR.

## Reading it

- Share counts **characters at the top of the ladder**, which over-represents builds that level and clear fast
  and builds streamers popularise. Bossing builds and expensive builds show up less.
- In week 1, shares follow league-start guides more than power. From week 2 on they say more.
- A skill at 20% is "proven to work", not "best". A rising share week on week is the more useful signal.
- Patch notes and hotfixes change this quickly: compare with `sources/patch-notes/` before trusting a snapshot
  older than the last hotfix.

## Snapshots

### 2026-12-10: Runes of Aldur (0.5, ended), 124,118 characters, latest snapshot

Baseline from the last 0.5 league. 1.0 reworks many skills and ascendancies, so treat this as history.

| Section | Top entries (share of characters) |
| --- | --- |
| Ascendancies | Spirit Walker 22%, Martial Artist 21%, Gemling Legionnaire 11%, Deadeye 7%, Oracle 5%, Infernalist 5%, Disciple of Varashta 4%, Stormweaver 3%, Titan 3%, Blood Mage 3% |
| Main skills | Herald of Ice 23%, Wild Protector 22%, Barrage 18%, Wolf Pack 16% |
| Spirit skills | Wind Dancer 35%, Ghost Dance 31%, Charge Regulation 31%, Herald of Ice 25% |
| Keystones and ascendancy passives | Wild Protector 22%, Chaos Inoculation 20%, Way of the Stonefist 20%, Runic Meridians 17% |
| Supports (all skills) | Magnified Area II 82%, Prolonged Duration II 76%, Cooldown Recovery II 74%, Rapid Casting II 46% |
| Anoints | Zarokh's Gift 15%, Thaumaturgic Generator 11%, Dominion 8%, Paragon 8% |
| Weapons | Quarterstaff 16%, Spear 11%, Bow / Quiver 9%, Wand / Sceptre 8% |
| Traits | Crit 78%, No Crit 76%, Physical 61%, Lightning 47% (poe.ninja's figures; categories overlap) |
