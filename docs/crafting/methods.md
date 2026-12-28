---
verified_patch: 0.5.5 mechanics, checked against 1.0.0 notes
confidence: standard community methods built from the rules in README.md and currency.md; odds are estimates
sources: docs/crafting/*.md, scripts/odds.py, data/market/
---
# Crafting methods: what order to use things in

Every method follows the same logic: **fix the base first, add mods while slots are open, control which
side (prefix/suffix) changes, lock what is good, perfect values last, corrupt only at the very end.**

## Step 0: decide if crafting beats buying

1. Price the finished item on the trade site (search the exact mods you need).
2. Price the inputs with `data/market/ninja-<league>.jsonl` (`divine_value`).
3. Estimate attempts with `scripts/odds.py` (chance of the mod you need per action) and multiply.
4. Craft only when expected cost is clearly below the buy price, or when the item cannot be bought.

## Step 1: the base

- Pick the base type with the best implicit and base defences/damage for the build (`data/items/bases.jsonl`).
- Item level 82 for top tiers on most mods (check your target tier's `required_level`).
- Quality and sockets: add quality before selling or using; Artificer's Orb for sockets.
- Exceptional bases (ilvl 78+, extra quality up to 30% or an extra socket) are worth more as crafting bases.

## Step 2: get to a good start

| Situation | Method |
| --- | --- |
| You need one specific mod | Essence on a magic base (Transmute, then essence) to guarantee it |
| You need two good mods on one side | Transmute + Augment (Greater/Perfect versions skip low tiers), keep good magic bases, then Regal |
| Cheap filler bases | Alchemy (4 mods) and judge |
| Rare drop with 2-3 great mods | Start from it; open slots are your crafting room |

Greater and Perfect orbs raise the floor (min mod level 35/50 for Regal/Exalt/Chaos, 44/70 for
Transmute/Augment). Use them on ilvl 82 bases when low tiers would ruin the item.

## Step 3: fill the open slots

- **Exalted Orb + Sinistral/Dextral Exaltation** adds to the side that still has room and has the better odds.
- **Omen of Greater Exaltation** adds two mods at once; use when both outcomes are acceptable.
- **Catalyst quality + Omen of Catalysing Exaltation** on rings/amulets pushes the roll toward one mod type.
- **Desecration** fills one slot with a choice of three (one can be an exclusive mod on ilvl 65+ items). Use
  Necromancy omens to pick the side, Liege/Sovereign/Blackblooded for a named lich mod, Abyssal Echoes to
  reroll the offer once. Only one desecrated mod per item.

Check odds first: `python3 -I scripts/odds.py "<base>" 82 --suffix --exclude <groups already on item>`.

## Step 4: fix bad mods

| Goal | Tool |
| --- | --- |
| Remove a bad prefix/suffix and leave the slot open | Orb of Annulment + Sinistral/Dextral Annulment |
| Replace a bad mod in one go | Chaos Orb + Sinistral/Dextral Erasure, or Whittling if the bad mod is the lowest level |
| Replace with a guaranteed mod | Perfect or Corrupted Essence + Sinistral/Dextral Crystallisation |
| Remove a desecrated mod | Orb of Annulment + Omen of Light |

Annulment without an omen can hit your best mod. Lock key mods before risky steps.

## Step 5: lock

- **Fracturing Orb** on a rare with at least 4 fracturable mods fractures one at random (1.0 rule). Best when
  most mods on the item are the ones you want locked, typically 4-mod items with 3 or 4 key mods.
- 1.0 league material (Conquerors of Wraeclast) reforges unwanted mods into random fractured mods; treat its
  output as permanent once applied.
- **Hinekora's Lock** before an expensive action to preview the result.

## Step 6: perfect and finish

1. **Divine Orb** until values are good (values only; mods do not change).
2. Optional **Omen of Sanctification + Divine Orb** on a rare: 0.78-1.22x all explicit values, then mostly
   locked. Only on finished items.
3. Optional **Vaal Orb** last: can add a socket, Vaal enchantment, magnitude change, or brick the item.
   Corrupted items cannot be crafted further (Architect's Orb, Orbs of Sacrifice are the exceptions).
4. Socket runes, soul cores or talismans; these can be replaced later and even work on corrupted items.

## Jewels

Rare jewels hold 2 prefixes + 2 suffixes. Use Liquid Emotions for guaranteed crafted mods (table and prices: `profit-crafts.md` section 1), Refined catalysts for
quality, Preserved Cranium for desecration. 1.0 narrowed many jewel ranges and removed crit chance, bleed, blind,
daze and weapon-specific speed mods from jewels.

## Checklist before any expensive action

- [ ] Is the mod group I want still possible (not blocked by an existing mod of the same group)?
- [ ] Is my ilvl high enough for the tier and for the min mod level of the orb?
- [ ] What is the chance per attempt (odds.py) and the cost per attempt (ninja prices)?
- [ ] What is the worst outcome, and can I undo it?
