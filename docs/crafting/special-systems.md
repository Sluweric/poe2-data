---
verified_patch: 0.5.5 + 1.0.0 notes
confidence: poe2wiki (Desecrated modifier, Essence, Crafting pages) and game text; marked where unverified
sources: poe2wiki.net, data/items/essences.jsonl, data/items/socketables.jsonl
---
# Special crafting systems

## Desecration

- Bones (see currency.md) add one **unrevealed** desecrated mod to a rare item. It occupies a prefix or suffix
  slot even while unrevealed.
- Reveal at the **Well of Souls** (Act 2): choose one of three offered mods of that affix type.
- On ilvl 65+ non-jewel items, at least one option is an **exclusive** desecrated mod if one exists for that
  item type. Body armour, helmets, gloves and boots have no exclusive desecrated prefixes; sceptres have none.
- Only one desecrated mod per item through crafting (Omen of Putrefaction and some uniques are exceptions).
  Desecrated mods are not crafted mods, and in 1.0 cannot be fractured.
- Jewel desecrated mods ("Lightless", "of the Abyss") ignore lich-specific omens.
- Exclusive desecrated mods: `data/mods/mods.jsonl` with `"domain":"desecrated"`.

## Essences

- Lesser, normal, Greater: magic item to rare plus one guaranteed mod.
- Perfect and Corrupted (Abyss, Breach, Delirium, Horror, Hysteria, Insanity): on a rare, remove a random mod
  and add the guaranteed mod. Crystallisation omens choose which side gets removed.
- The guaranteed mod per item class is in `data/items/essences.jsonl` (`mods_by_slot` maps item class to a mod
  id in `data/mods/mods.jsonl`).
- Vaal Orb on an essence monster can add, reroll or upgrade essences (Perfect can become Corrupted).
- 1.0: Essence of the Breach now adds +20% maximum quality as a fractured mod.

## Fracturing

- Fractured mods cannot be removed, rerolled or have their values changed.
- 1.0: Fracturing Orb needs at least 4 fracturable mods; desecrated mods are not fracturable.
- 1.0 league reforging material creates random fractured mods (details pending).

## Sanctify

Omen of Sanctification + Divine Orb on a rare: explicit values are multiplied by 0.78-1.22 and the item becomes
Sanctified, which blocks most further crafting.
Skill levels round to the nearest whole number: +3 becomes +4 in about 13%, stays in 73%, drops to +2 in 14% (counted on 1,085 listed amulets,
2026-12-29; poe2wiki says "rounded up", which the counts do not fit). Recipe: `big-crafts.md`, craft C.

## Corruption

See currency.md. Corruption is the last step. The Corruption Altar in Jiquani's Sanctum works like a Vaal Orb
once per character. Atziri's Temple crafting rooms offer special crafts on corrupted items.

## Augment sockets

- Weapons and armour have augment sockets (Artificer's Orb adds up to the limit; Vaal Orb can exceed it).
- Runes, soul cores, talismans and idols give a different effect per item type: `data/items/socketables.jsonl`.
- Socket-bound augments (1.0: all Aldur's Legacy runes) cannot be extracted.
- 1.0 changed many rune values (e.g. Iron Rune on wand/staff 25/40/50/60% spell damage). The data shows 0.5
  values until the 1.0 export; check the notes section "Item Changes".

## Benches and NPCs

| Bench | Use |
| --- | --- |
| Salvage Bench | turns weapons/armour with quality or sockets into quality currency |
| Forgemaster's Bench (was Reforging Bench) | three items of one base type in, one similar item out; upgrades Liquid Emotions and waystones by one tier, randomises essences and catalysts |
| Well of Souls | reveals desecrated mods |
| Verisium Anvil (Runeforging) | changes eligible bases to Runeforged or Runemastered variants. Recipes for uniques: `data/items/unique-forging.jsonl` (poe2db), profit: `scripts/forging.py profit`, rules: [profit-crafts.md](profit-crafts.md) |
| Hooded One (1.0) | reshapes skill/support gems into uncut gems of the same level for gold |
