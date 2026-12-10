---
verified_patch: 1.0 tooling (written 2026-12-10, before launch)
confidence: the PoB-code route works today; the poe.ninja route is checked on the site; the API route is untested
sources: https://www.pathofexile.com/developer/docs/authorization, https://poe.ninja/posts/dawn-of-the-hunt, https://poe.ninja/docs/api, scripts/my_builds.py, scripts/pob.py
---
# Your own characters: getting them into this repo

To answer "what should I change or upgrade next?" for a real character, Path of Building (PoB) needs that
character. Saved builds live in `my-builds/` and `scripts/my_builds.py` recalculates them.

## Three ways in, best first

| Route | How | Fresh? | Works from a cloud session? |
| --- | --- | --- | --- |
| 1. PoB code from your PoB | In PoB on your PC: Import/Export Build, import the character (your PoB is already linked to your account), then "Generate" and copy the code. Paste it in the chat or run `my_builds.py add <name> "<code>"` | As fresh as your last import | Yes, once pasted |
| 2. poe.ninja character page | Link your account once on `https://poe.ninja/account`; poe.ninja then lists your characters (refresh button on the account page). Give Claude the character's poe.ninja URL; Claude opens it in the Claude app's browser and copies the PoB code from the page | As fresh as your last refresh on poe.ninja | Only with your computer online (built-in browser) |
| 3. Official character API | `GET https://api.pathofexile.com/character/poe2/<name>` returns the character JSON; `scripts/pob.py import <file.json>` turns it into a build | Live | No, see below |

## Why not live from the official API

- Your PoB connection uses **PoB's own OAuth client and your login token**, stored by PoB on your PC. That token
  belongs to PoB; reusing it from a script is outside GGG's terms for OAuth clients, and public-client tokens
  expire after 10 hours anyway (refresh tokens after 7 days).
- A script of our own would need **its own OAuth client registered with GGG** (developer docs:
  `https://www.pathofexile.com/developer/docs`). GGG reviews these by hand; for a one-person tool approval is
  uncertain and slow. Not worth it while routes 1 and 2 work.
- Cloud sessions cannot reach pathofexile.com at all (Cloudflare), so the scheduled routine could not call it.

## Recommended loop

1. After a session where gear or tree changed: export from PoB and save it (`my_builds.py add`), or tell Claude
   your poe.ninja link.
   Before saving, set the real main skill and combat config, or every number is off: the export's main skill is
   whatever was selected in game (monkmonstar exported Rend, not Whirling Assault), and PoB's default config
   leaves charges and conditions off. Save the code that `pob.py --main "<Skill>" --config ... stats` uses
   (`docs/pob.md`); `my-builds/monkmonstar.pob` is saved this way.
2. `python3 -I scripts/my_builds.py check` shows DPS, life, ES, EHP and resistances, and what changed since the
   last check. The daily routine runs it after every patch, hotfix or PoB update, so a nerf to your build shows
   up in the update PR with numbers.
3. `python3 -I scripts/my_builds.py next <name>` ranks the next passive points by damage per point.
4. For gear: price candidates with `docs/trading/README.md` (`scripts/trade.js`), then test them with
   `scripts/pob.py swap` before buying. For tree changes: `pob.py respec` and `scripts/treemap.py`
   (`docs/pob.md`, "Reviewing a real character"). Weapon set 2 passives read 0 in PoB; ask what they are for.

## Characters

| Name | League | Build | Notes |
| --- | --- | --- | --- |
| monkmonstar | Standard | Monk, Martial Artist, Whirling Assault in Hollow Form, quarterstaff | Weapon set 2 holds Rend; its passives stretch Rend's buff (Eric, 2026-12-10). Reviewed 2026-12-10 |

PoB is a community model and is still on the 0.5 tree until it ships 1.0 (`scripts/pob_check.py`); trust the
game when they disagree.
