---
verified_patch: 0.5.5 data (descriptions are game text) + 1.0.0 patch notes
confidence: descriptions from game files; minimum modifier levels from poe2db; Vaal outcomes from poe2wiki
sources: data/items/currency.jsonl, poe2db.tw item pages, poe2wiki Crafting page
---
# Crafting currency and omens

Exact game text for every item is in `data/items/currency.jsonl` (`description`, `directions`).
`traded_on_ninja: true` marks items that are actually traded in the current league; items without it are
often PoE1 leftovers in the game files.

## Rarity changes

| Currency | Use on | Effect | Min mod level |
| --- | --- | --- | --- |
| Orb of Transmutation | Normal | Magic with 1 mod | - |
| Greater / Perfect Orb of Transmutation | Normal | Magic with 1 mod | 44 / 70 |
| Orb of Alchemy | Normal or Magic | Rare with 4 random mods (not flasks/charms/relics) | - |
| Regal Orb | Magic | Rare, keeps mods, adds 1 | - |
| Greater / Perfect Regal Orb | Magic | as Regal | 35 / 50 |
| Lesser / normal / Greater Essence | Magic | Rare, adds the essence's guaranteed mod | essence tier |
| Orb of Chance | Normal | Becomes a random unique of that base, or the item is destroyed | - |

## Adding, removing, rerolling mods

| Currency | Use on | Effect | Min mod level |
| --- | --- | --- | --- |
| Orb of Augmentation | Magic | Adds 1 mod (max 2) | - |
| Greater / Perfect Orb of Augmentation | Magic | as above | 44 / 70 |
| Exalted Orb | Rare | Adds 1 mod (max 6) | - |
| Greater / Perfect Exalted Orb | Rare | as above | 35 / 50 |
| Chaos Orb | Rare | Removes 1 random mod, adds 1 random mod | - |
| Greater / Perfect Chaos Orb | Rare | as above; the added mod has a minimum level | 35 / 50 |
| Orb of Annulment | Magic or Rare | Removes 1 random mod | - |
| Perfect / Corrupted Essence | Rare | Removes 1 random mod, adds the guaranteed mod | essence tier |
| Fracturing Orb | Rare with at least 4 fracturable mods (1.0) | Fractures 1 random mod; not on already fractured items | - |
| Divine Orb | Any non-corrupted | Rerolls the numeric values of mods within their ranges; also updates old uniques when the notes say so | - |
| Chilling / Blazing / Crackling / Void Flux | Magic or Rare | 1.0: turns one random resistance mod into cold / fire / lightning / chaos resistance | - |
| Hinekora's Lock | Any | Lets you preview the next currency used; any change to the item removes the preview | - |

## Desecration (Abyss bones)

| Item | Use on | Notes |
| --- | --- | --- |
| Gnawed / Preserved / Ancient Rib | Rare armour | Gnawed: max item level 64. Ancient: min mod level 40 |
| Gnawed / Preserved / Ancient Jawbone | Rare weapon or quiver | as above |
| Gnawed / Preserved / Ancient Collarbone | Rare amulet, ring, belt | as above |
| Altered Collarbone | Rare amulet, ring, belt | chance for "otherworldly" (Breach) mods |
| Preserved Cranium | Rare jewel | |

How it works is in [special-systems.md](special-systems.md#desecration).

## Omens (activate in inventory; affect the next matching action)

| Omen | Modifies | Effect |
| --- | --- | --- |
| Sinistral / Dextral Exaltation | Exalted Orb | adds only a prefix / only a suffix |
| Greater Exaltation | Exalted Orb | adds two mods |
| Catalysing Exaltation | Exalted Orb | consumes catalyst quality to raise the chance of that mod type: weight x5 at 20% quality, x7.5 at 40% (poe2wiki, tested in 0.4) |
| Sinistral / Dextral Erasure | Chaos Orb | removes only a prefix / only a suffix |
| Whittling | Chaos Orb | removes the lowest-level mod |
| Sinistral / Dextral Annulment | Orb of Annulment | removes only a prefix / only a suffix |
| Light | Orb of Annulment | removes only desecrated mods |
| Sinistral / Dextral Necromancy | Desecration | adds only a prefix / only a suffix |
| Abyssal Echoes | Revealing | reroll the three offered options once |
| the Liege / the Sovereign / the Blackblooded | Weapon or jewellery desecration | guarantees an Amanamu / Ulaman / Kurgal mod |
| Putrefaction | Desecration | replaces all mods with up to 6 unrevealed mods and corrupts the item; never lich mods, ignores the minimum level of Ancient bones (poe2wiki) |
| Sinistral / Dextral Crystallisation | Perfect or Corrupted Essence (and Alloys) | removes only a prefix / only a suffix |
| Sanctification | Divine Orb on a Rare | Sanctifies the item: values multiplied by 0.78-1.22, then mostly locked |
| the Blessed | Divine Orb | rerolls only implicit mods |
| Chance | Orb of Chance | item is not destroyed |
| the Ancients | Orb of Chance | always a unique of the same item class (any unique of that class) |

Drop-disabled omens mentioned by the wiki (Sinistral/Dextral Alchemy and Coronation, Greater Annulment,
Corruption) are not obtainable in 0.5; do not plan around them unless 1.0 data shows them.

## Quality

| Item | Use on | Effect per 1% quality |
| --- | --- | --- |
| Blacksmith's Whetstone | Martial weapons | 1% more local physical damage |
| Arcanist's Etcher | Wands, staves, sceptres | +1% inherent skill quality |
| Armourer's Scrap | Armour | 1% more local defences |
| Glassblower's Bauble | Flasks | 1% more recovery |
| Gemcutter's Prism | Skill gems | gem-specific bonus |
| Catalysts (Xoph's, Tul's, Esh's, Flesh, Neural, Carapace, Reaver, Sibilant, Skittering, Adaptive, Chayula's, Uul-Netol's, Necrotic) | Rings, amulets (Refined: jewels) | 1% increased magnitude of mods with that tag; replaces other quality types; default max 20% |
| Vaal Infusers | as their normal version | up to +10% over the max, chance to corrupt each use |

1.0: hard cap on item quality is 50%.

## Sockets and augments

| Item | Effect |
| --- | --- |
| Artificer's Orb | Adds an augment socket: max 2 on two-handers and body armour, 1 on other weapons and armour |
| Lesser / Greater / Perfect Jeweller's Orb | Sets a skill gem to 3 / 4 / 5 support sockets |
| Runes, Soul Cores, Talismans, Idols | Socket into augment sockets; effect depends on item type, see `data/items/socketables.jsonl` |
| Orb of Extraction | Destroys the item and returns non socket-bound augments |

## Corruption

| Item | Effect |
| --- | --- |
| Vaal Orb | Corrupts. Possible outcomes: no change; reroll up to 3 mods; 0.78-1.22x explicit magnitude; add/remove a socket (ignores limit); add a Vaal enchantment; quality +/- up to 10% on caster weapons, gems, flasks, charms; jewels can gain or lose a mod beyond limits |
| Architect's Orb | Corrupted equipment/jewel: chance to add a second Vaal enchantment (Twice Corrupted), destroys on failure |
| Kopec's / Yaomac's / Yugul's Orb of Sacrifice | Upgrades a Vaal enchantment on armour / weapon or quiver / jewel and removes a random mod |
| Vaal Cultivation Orb | Corrupted Vaal unique: replaces up to 2 mods; other corrupted uniques: becomes another corrupted unique of the class |
| Crystallised Corruption | Corrupted skill gem: second corruption, can destroy it |

## Jewel crafting (Delirium)

Liquid Emotions (Diluted/normal/Concentrated/Potent, plus Ancient versions for Time-Lost jewels) remove a random
mod from a rare jewel and add a guaranteed crafted mod. 1.0 changed several outcomes (see README.md).
