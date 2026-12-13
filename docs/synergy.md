---
verified_patch: 0.5.5.10 data + 1.0.0 notes (curated entries); wiki notes fetched 2026-12-10
confidence: links are DERIVED from stat id words, Path of Building's reading and skill text (rough, candidates only); curated entries cite their source
sources: scripts/synergy.py, sources/synergy/mechanics.json, sources/synergy/curated.jsonl, sources/wiki/interactions.jsonl, data/stats.jsonl
---
# Synergies: what makes, spends and pays off on each mechanic

Strong builds combine sources that feed each other: a skill that makes Shock, a node that pays off against Shocked
enemies, a unique that spends Shock for damage. The game data names every line by a stat id, but it does not say
how two lines combine. This catalogue adds that layer: a list of game **mechanics** (charges, Infusions, Remnants,
Combo, Glory, Rage, ailments, debuffs, minions, totems, ...) and, for every skill, support, passive, ascendancy
node and unique, its **role** towards each mechanic. A synergy is a chain through a shared mechanic.

Use it in step 5 of `docs/scaling.md` ("multipliers on multipliers") and step 3 of `docs/build-planning.md`.

## Commands

```
python3 -I scripts/synergy.py skill "Arc"              # what Arc makes/spends/needs, then everything on the other side
python3 -I scripts/synergy.py mechanic "Infusion"      # every producer, consumer, payoff and scaler, + wiki and patch notes
python3 -I scripts/synergy.py asc "Stormweaver"        # per ascendancy node: mechanics it uses, skills that feed them
python3 -I scripts/synergy.py queue [--asc X] [--kind keystone|notable|unique]   # lines nothing explains yet
python3 -I scripts/synergy.py mechanics                # the mechanic list with link counts per role
python3 -I scripts/synergy.py build                    # regenerate data/synergy/ (scripts/update.sh runs it)
```

`skill` and `mechanic` also print the newest patch-note lines that name the skill or mechanic (they override the
data until it is rebuilt), poe2wiki interaction notes, and curated entries.

In SQL (`scripts/db.py sql`): tables `mechanics`, `synergy_links` (mechanic, role, type, entity_id, name, detail,
source, evidence, line) and `synergy_queue`.

```sql
-- Ascendancy nodes that pay off on something a lightning skill can make
SELECT DISTINCT l.detail, l.name, l.mechanic, l.line FROM synergy_links l
 WHERE l.type = 'node' AND l.role = 'requires' AND l.detail NOT IN ('small', 'notable', 'keystone')
   AND l.mechanic IN (SELECT mechanic FROM synergy_links s JOIN gem_tags t ON t.gem_id = s.entity_id
                       WHERE s.type = 'skill' AND s.role = 'produces' AND t.tag = 'Lightning');
```

## Roles

| Role | Meaning | Look for on the other side |
| --- | --- | --- |
| produces | makes, applies or grants it (chance to Shock, gain a Power Charge, leaves an Infusion) | requires, consumes, scales |
| consumes | spends it for an effect (Consumes a Fire Infusion, per Glory consumed) | produces, scales |
| requires | pays off while it exists or per unit (damage against Shocked enemies, per Power Charge) | produces, scales |
| scales | makes it bigger, longer or more numerous (Shock magnitude, +1 maximum Infusions) | produces, requires |
| triggers | fires or is fired by it (Cast on..., chance to be triggered by Infusion) | produces |
| blocks | prevents it (cannot consume charges; on you, often an immunity) | check before combining |
| related | mentions it, role unclear | read the line |

## How links are made (and how wrong they can be)

| Source (`source` field) | How | Reliability |
| --- | --- | --- |
| `stat` | The stat id contains the mechanic's words (`sources/synergy/mechanics.json` `stat`); the words around it give the role (`per_`, `while_`, `vs_` = requires; `gain_`, `chance_` = produces; `consum` = consumes) | Good for flags like `active_skill_consumes_a_fire_infusion`; the role can be wrong on long ids |
| `pob` | Path of Building's reading of the stat (`data/stats.jsonl` `conditions`, `pob_mods`): a condition such as `ActorCondition:Shocked` = requires; a flag such as `Condition:Onslaught` = produces | Good: this is what PoB's math uses |
| `text` | Skill descriptions and lines PoB does not read; the verb near the mechanic's word gives the role | Rough: a sentence with two mechanics can link both |

Known limits: damage types and damage layers are not mechanics here (use `scripts/db.py scales` and
`docs/scaling.md`); identical small nodes repeat (shown once with a count); mods on crafted items are not linked.

## Research queue

`data/synergy/research-queue.jsonl` lists ascendancy, keystone, notable and unique lines that Path of Building
does not read, that no mechanic rule links and that have no damage layer. These are the bespoke mechanics (on
2026-12-10, 0.5 data: 25 ascendancy, 1 keystone, 34 notable and 78 unique lines; e.g. Archon buffs, Concentration,
Puppet Master). Each needs a wiki read or a build write-up before anyone can say what it combines with. Coverage
is printed by `scripts/check.py`.

## poe2wiki interaction notes

`sources/wiki/interactions.jsonl`: the "Skill functions and interactions" section of every skill page that has
one (292 pages) and the mechanics section of 63 mechanic pages, with the page URL and revision id. `mentions`
lists the skills, uniques and nodes each note links to, so a note on Ice Nova shows up for Frostbolt too. These
are community-written (CC BY-NC-SA 3.0): check them in game or in Path of Building.

Refresh (the wiki blocks cloud sessions): in the built-in browser on any poe2wiki page, search
`insource:"functions and interactions"` with `action=query&list=search`, fetch the pages' wikitext 50 at a time
with `prop=revisions&rvslots=main`, keep the section text and its `[[links]]` / `{{il|...}}` targets, and write the
same JSONL fields. A result too large for the browser tool is saved to a file the session can parse.

## Curated synergies

`sources/synergy/curated.jsonl`, one combo per line, hand-written and cited:

```
{"id", "title", "chain": [{"type", "name", "role", "mechanic"}], "how": "<exact game or patch text>",
 "source": "<file:line or URL>", "patch": "1.0.0", "status": "works | nerfed | changed | unverified ..."}
```

Add an entry only with a source: the patch notes, the game text, Path of Building, or a build write-up with a
link. Combos GGG nerfs by name were above intended: record them with status `nerfed`. Decided with Eric
(2026-12-10): build the machinery on 0.5 data now, curate combos after the 1.0 export (many ascendancy nodes
change in 1.0). MVP pace: no separate project; a few combos at a time during the daily update's open 1.0 checks
(`docs/known-gaps.md` row 11, `docs/daily-update.md`), research queue and ascendancy notables first.

## 1.0

The links are built from 1.0 data since 2026-12-12 (1.0.0.2.8 since 2026-12-13) (tree, gems, mods; uniques still 0.5). `skill` and
`mechanic` still print the 1.0 patch-note lines, which matter for uniques. The research queue went from 433 to 370
lines and links from 5830 to 6091 after the 1.0 rebuild; curated entries still need a re-check against the 1.0 node and gem text.
