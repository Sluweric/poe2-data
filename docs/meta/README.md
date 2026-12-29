---
verified_patch: 1.0.1 (Conquerors of Wraeclast, read 2026-12-28); 0.5 baseline kept below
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

### 2026-12-28: Conquerors of Wraeclast (1.0), 248,336 characters of level 85 or higher

| Section | Top entries (share of characters) |
| --- | --- |
| Ascendancies | Master at Arms 23%, Acolyte of Chayula 11%, Knight 8%, Infiltrator 7%, Infernalist 6%, Ritualist 6%, Assassin 5%, Deadeye 5%, Gemling Legionnaire 4%, Titan 4% |
| Main skills | Engage 27%, Eviscerate 22%, Sandblast 21%, Herald of Ice 16% |
| Spirit skills and supports | Berserk 25%, Rage III 38% |
| Items | Rare Ring 97%, Rare Amulet 76%, Rare Jewel 75%, Heart of the Well 50%, Pale Sovereign's Demand 36%, Nascent Hope 36%, Greentusk 29%, Constricting Command 10%, Pragmatism 10%, Chernobog's Pillar 8% |
| Anoints | Bestial Rage 7%, Honed Blade 6%, Gigantic Following 5%, Zarokh's Gift 5%, Fervour 4% |
| Weapons | Dual two-hand swords 15%, Bow / Quiver 11%, Dual daggers 9%, Sceptre / Shield 7%, Staff 6% |
| Traits | No Crit 89%, Physical 53% |

**By weapon setup** (same day, filter "Weapon Configuration"; what the buyers of crafted items play):

| Setup | Characters | Ascendancies | Damage and crit tags | Wears |
| --- | --- | --- | --- | --- |
| Dual two-hand swords | 36,852 (15%) | Master at Arms 93% | Physical 94%, Chaos 23%, Fire 21%; No Crit 99%. Berserk 63%, Rage III 81% | Greentusk 94%, rare two-hand sword 93%, rare amulet 89%, rare jewel 71%, rare body armour 50%, rare belt 50% |
| Bow / Quiver | 26,881 (11%) | Deadeye 37%, Infiltrator 23%, Acolyte of Chayula 22% | Fire 85%, Cold 70%, Chaos 22%, Physical 22%, Lightning 16%; No Crit 97% | Rare helmet 93%, rare gloves 87%, rare jewel 86%, The Flame of Hope 84%, rare amulet 83%, rare bow 70% |
| Dual daggers | 23,273 (9%) | Acolyte of Chayula 44%, Assassin 35%, Infiltrator 18% | Chaos 71%, Physical 41%, Cold 11%; No Crit 64%, Crit 56% | Rare dagger 99%, rare helmet 90%, rare amulet 84%, rare jewel 82%, rare body armour 70% |
| Sceptre / Shield (read 2026-12-29) | 17,946 (7%) | Knight 62% | Physical 87%. Rage III 64% | Rare jewel 62% |
| Staff (read 2026-12-29) | 15,508 (6%) | Stormweaver 28%, Blood Mage 19%, Infernalist 14%, Lich 14% | not read | Rare jewel 78% |

Tags overlap, so they add up to more than 100%.

### 2026-12-10: Runes of Aldur (0.5, ended), 124,118 characters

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
