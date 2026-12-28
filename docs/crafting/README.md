---
verified_patch: 0.5.5 data + 1.0.0 patch notes
confidence: rules from game data and poe2wiki; 1.0 deltas from official notes
sources: data/items/currency.jsonl, data/mods/, poe2wiki Crafting and Item pages, sources/patch-notes/1.0.0.md
---
# Crafting: how item modifiers work

Read this first, then [currency.md](currency.md) (what every orb and omen does) and
[methods.md](methods.md) (which order to use them in). Special systems are in
[special-systems.md](special-systems.md). Crafts to make money with, and what was already checked:
[profit-crafts.md](profit-crafts.md).

## The item model

| Rarity | Explicit mods | Notes |
| --- | --- | --- |
| Normal | 0 | Starting point for Transmutation, Alchemy, Chance |
| Magic | up to 1 prefix + 1 suffix | Flasks, charms, relics are capped here |
| Rare | up to 3 prefixes + 3 suffixes | Rare jewels: 2 + 2 |
| Unique | fixed list | Only Divine Orb (values), Vaal Orb, Vaal Cultivation Orb (corrupted Vaal uniques) change them |

Rules that decide every roll:

1. **Pool**: a mod can roll only if the base's tags allow it. The exact pool per base is in
   `data/mods/pools/<Class>.json`, keyed by the base's tag set (e.g. `int_armour,body_armour,armour,default`).
2. **Item level**: a tier is available only if its `required_level` (the mod level) is at or below the item level.
   Top tiers mostly sit at mod level 75-82, so ilvl 82 bases are the standard crafting bases.
3. **One mod per group**: two mods with the same `groups` value can never coexist (e.g. two `IncreasedLife` tiers).
4. **Weights**: GGG keeps real weights server-side. Game files only say can/cannot. Craft of Exile's
   estimates are in `data/mods/weights-coe.jsonl`; `scripts/odds.py` turns them into chances.
5. **Minimum modifier level**: Greater/Perfect orbs and Ancient bones only add mods at or above a mod level
   (see currency.md). They cannot be used on items whose ilvl is below that level.
6. **Locked states**: Corrupted, Sanctified, Mirrored and fractured mods block most crafting. Fractured mods
   cannot be removed, rerolled or have values changed, but the rest of the item can still be crafted.
7. **Item level of drops**: area level, +1 from rare monsters, +2 from unique monsters.

## Where the facts live

| Question | File |
| --- | --- |
| What does currency X do, what can it be used on | `data/items/currency.jsonl` (`description`, `directions`), [currency.md](currency.md) |
| Which mods can roll on base Y at ilvl Z | `python3 -I scripts/odds.py "<base>" <ilvl>` or `data/mods/pools/` |
| Exact text and ranges of a mod tier | `data/mods/mods.jsonl` (search by `id` or `groups`) |
| Essence guaranteed mods | `data/items/essences.jsonl` (`mods_by_slot` holds mod ids) |
| Runes, soul cores, talismans (socketables) | `data/items/socketables.jsonl` |
| Is it worth doing | `data/market/ninja-*.jsonl` prices, [../trading/README.md](../trading/README.md) |

## 1.0 changes that matter for crafting

From `sources/patch-notes/1.0.0.md`, section "Item Changes". The mod, base and currency data is 1.0 since
2026-12-12 (spot-checked: body armour life T1 +225-250, spell levels as prefixes, Iron Rune 25/40/50/60%):

- Spell-level mods on staves, wands and foci are now **prefixes** (were suffixes) and lower: staff +4 all
  spells / +5 specific type, wand +3 / +4, focus +1. Caster % damage prefixes became "more damage" mods.
  Highest more-damage tiers: wand 52-57% and staff 88-99% (Runic), focus 20-21% (Occultist's);
  hybrid "more Spell Damage & maximum Mana" tiers up to Lich's. Focus spell levels max +1 (was +2).
- New caster suffixes (wands and staves): Curse effect, Decay amount, 10-20% chance for spells to fire
  2 additional projectiles, +1/+2 maximum Elemental Infusions, Exposure effect, Withered magnitude, chance to
  gain an additional Power Charge; sceptres: Puppet Master stack chance on Command skills. Full tier list in
  the section "Updates for 11/12/26 (NZT)" at the end of `sources/patch-notes/1.0.0.md` (GGG addendum, fetched 2026-12-11).
- The "of Amanamu" desecrated suffix on foci (+1-2 minion skill levels) is now an Amanamu prefix (+1).
- New implicits on many bow, spear, quarterstaff and crossbow bases (e.g. Striking Spear +20 Spirit, Helix
  Spear "Physical Damage with Hits is Lucky", Varnished/Engraved Crossbow loads an additional bolt); existing
  items keep the old implicit. Stout Crossbow can no longer be obtained. Same addendum.
- Fracturing Orb now needs at least 4 **fracturable** mods. Desecrated mods cannot be fractured.
- Fluxes (Chilling/Blazing/Crackling/Void) now convert **one random** resistance mod, not all of them.
- Critical Hit Chance on martial weapons is now local increased % (T1 57-66%). Gloves lose Crit Damage Bonus
  mods and gain Crit Chance mods. Jewels lose crit chance, bleed/blind/daze chance and weapon-specific speed.
- Body armour life T1 is now +225-250 (was +200-214). Many jewel ranges narrowed; radius jewels -30% radius.
- Item quality hard cap is 50% (was 40%). Shields split into Tower Shields, Crest Shields and Targes.
- 18 new weapon suffixes, 16 new jewel mods, 14 new Time-Lost jewel mods, new belt flask-charge prefixes.
- League mechanic (Conquerors of Wraeclast): a new material reforges gear, replacing unwanted mods with random
  **fractured** mods that stay locked through later crafts. The 1.0 data names the materials (ids
  `ConquerorsReforge*` in `data/items/currency.jsonl`): a Forgemark replaces "a modifier of your choice" (weapon
  or quiver: Crimson / Sanguine / Sovereign Iron; armour or belt: Scarlet / Incurable / Undying Hide; amulet or
  ring: Vermilion / Auric / Eternal Gold, for Forgemark / Greater / Perfect; jewel: Raw Bloodstone); Crimson
  Copper / Leather / Silver, renamed Sanguar Resin / Thread / Oil in 1.0.0c, apply an Upgrading Forgemark (raise that mod's tier at the bench); Bloodvials of
  Eldra (armour), Komaki (weapon), Rithva (amulet or ring) and Sevira (amulet or belt) apply a Bloodmark in place
  of a suffix. Guides (27 Dec 2026) say a Forgemark rolls the item's normal pool and a Bloodmark a small own pool; an item
  can be reforged once and must have no fractured mod. The game data does not state the odds (`docs/known-gaps.md`).
- Shield classes in the data since 1.0: `TowerShield` (Str), `CrestShield` (Str/Int), `Targe` (Str/Dex,
  grants Parry); mod pools `Tower_Shields.json`, `Crest_Shields.json`, `Targes.json`.
- The Reforging Bench is renamed Forgemaster's Bench. The Hooded One can turn skill and support gems back
  into uncut gems of the same type and level for gold.
- Several Ritual omens for waystones (Chaotic Rarity/Quantity/Monsters/Effectiveness) are no longer obtainable.

Existing items mostly keep old values; the notes say when a Divine Orb updates them.
