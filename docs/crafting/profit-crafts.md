---
verified_patch: 1.0.1 (data 1.0.1.2.2, prices of 2026-12-28 17:15 UTC, 1 divine = 350 exalted)
confidence: recipes, costs and item rules from game data and poe2db; sale prices are poe.ninja asking prices, not sales; rare-item prices NOT checked (trade site not reachable)
sources: scripts/forging.py, scripts/finish.py, data/items/unique-forging.jsonl, data/market/, sources/patch-notes/1.0.1.md, guides listed at the end
---
# Profit crafts: buy something half finished, finish it, sell it

Index of crafts that look profitable, and a list of everything already checked. All prices in exalted (ex).
Refresh before acting: `python3 -I scripts/prices.py`, then the commands below.

**What "profit" means here.** poe.ninja shows what sellers ask, not what buyers paid. So: make **one**, list it
under the cheapest live copy, and repeat only what sells within a day. Many listings prove supply, not demand.

## 1. Forge a cheap unique at the Verisium Anvil (best find, no luck involved)

Buy the plain unique, pay Verisium plus one Crest, get the Runeforged or Runemastered version, sell that.
Every material trades on the Currency Exchange. No failure chance.

Rules: the Anvil opens with the quest The Runeseeker (Act 4, Kingsmarch, Farrow). The item must not be corrupted. The
Anvil shows the result, cost and level before you pay; check that the rolls you paid for stay. Forge before
adding anything that corrupts. The step cannot be undone.

`python3 -I scripts/forging.py profit` ranks all 311 recipes (`--max-cost 40` for a small budget). It sells 25%
under the asking price, needs 60+ listings, and hides prices that fell over 40% in a week. Best on 2026-12-28:

Small budget, under 40 ex per item:

| Unique (plain) | Buy | Forge cost | Listed at | Copies | 7 days | Profit at -25% |
| --- | --- | --- | --- | --- | --- | --- |
| Crest of Ardura (Jingling Crest Shield) | 3 | 5: 250 Verisium + Medved's | 243 | 76 | +9% | 174 |
| Hrimnor's Hymn (Oak Greathammer), first step only | 3 | 5: 215 Verisium + Medved's | 223 | 65 | +60% | 160 |
| Ironbound (Warden Bow) | 9 | 6: 245 Verisium + Vorana's | 223 | 77 | +64% | 152 |
| Trenchtimbre (Spiked Club) | 6 | 12: 550 Verisium + Vorana's | 223 | 89 | -6% | 150 |
| Sculpted Suffering (Warpick) | 1 | 5: 250 Verisium + Medved's | 149 | 100 | +6% | 106 |
| Legionstride (Rough Greaves) | 1 | 8: 360 Verisium + Medved's | 146 | 146 | +14% | 101 |
| Rampart Raptor (Tense Crossbow), first step only | 1 | 6: 285 Verisium + Medved's | 134 | 239 | +5% | 94 |
| Blood Price (Fierce Greathelm) | 16 | 4: 170 Verisium + Medved's | 144 | 459 | +14% | 88 |
| Enfolding Dawn (Pilgrim Vestments) | 1 | 5: 230 Verisium + Medved's | 112 | 149 | +76% | 78 |

Larger budget, 50 to 160 ex per item:

| Unique (plain) | Buy | Forge cost | Listed at | Copies | 7 days | Profit at -25% |
| --- | --- | --- | --- | --- | --- | --- |
| Prism Guardian (Intricate Crest Shield) | 81 | 74: 3,500 Verisium + Uhtred's | 696 | 72 | -34% | 368 |
| Tidebreaker (Pointed Maul) | 3 | 105: 5,000 Verisium + Uhtred's | 518 | 256 | +7% | 281 |
| Alpha's Howl (Plumed Cap) | 81 | 78: 3,710 Verisium + Uhtred's | 581 | 68 | -1% | 277 |
| Winter's Bite (Glass Shank) | 20 | 111: 3,000 Verisium + Olroth's | 500 | 64 | -28% | 245 |
| Bones of Ullr (Lattice Sandals) | 16 | 36: 1,690 Verisium + Vorana's | 339 | 151 | -3% | 202 |

Svalinn (350 + 102, listed at 1,400, 451 copies) looks best on paper, but both prices moved over 100% in a week, so
check it live first. Enfolding Dawn is among the most used uniques in the sources below; for the others no
usage data was found.

Why a gap this large can exist: the recipe needs an unlock, thousands of Verisium and knowledge of which uniques have an
upgrade. It can also mean forged copies sell slowly. That is the one thing to test first.

## 2. Finish a rare with a bone and a lich omen

Buy a rare with **exactly one open affix** and good mods in the other five. A Preserved bone fills the slot and lets you
choose from three mods. A lich omen makes one option a mod of that lich. Each lich has only one to three mods per
weapon side, so the odds are high. With one open slot no side omen is needed.

| Buy this, with one open slot | Finish with | Cost | Wanted result | Chance |
| --- | --- | --- | --- | --- |
| Quarterstaff, open prefix | Preserved Jawbone + Blackblooded | 19 | 86-99% cold damage and freeze, or 15-25% cold penetration | 100% for one of them, 50% each |
| Bow, open prefix | Preserved Jawbone + Blackblooded | 19 | 30-40% more from quiver, or 25-35% terrain chain | 67% |
| Crossbow, open prefix | Preserved Jawbone + Liege | 4 | grenade +1 cooldown use, or 101-121% grenade damage | 67% |
| Staff, open prefix | Preserved Jawbone + Liege | 4 | 40-50% extra chaos damage, or +35-50 Spirit | 67% |
| Staff, open suffix | Preserved Jawbone + Sovereign | 3 | 25-35% chance for 2 more projectiles | 52% |
| Wand, open prefix | Preserved Jawbone + Sovereign | 3 | 21-25% extra physical damage | 50% |
| Dagger, open prefix | Preserved Jawbone + Sovereign | 3 | ambush damage, or double projectiles | 67% |
| Trap, open prefix | Preserved Jawbone + Blackblooded | 19 | +1 cooldown use for thrown traps | 33% |
| Trap, open suffix | Preserved Jawbone + Sovereign | 3 | +1 Trap Limit | 33% |
| Crossbow, open suffix | Preserved Jawbone + Sovereign | 3 | attacks chain an additional time | 33% |
| Two-hand sword, open suffix | Preserved Jawbone + Liege | 4 | 12-20% chance to echo Ready Stance skills | 33% |
| Amulet, open suffix | Preserved Collarbone + Sovereign | 39 | +1 to level of all skills | 17% |
| Body armour, open suffix | Preserved Rib | 5 | good elemental or chaos resistance | 52% |
| Boots, open suffix | Preserved Rib | 5 | good elemental or chaos resistance | 43% |
| Belt, open suffix | Preserved Collarbone | 39 | good resistance | 47% |
| Quiver, open prefix | Preserved Jawbone | 3 | 20-30% projectile hit damage beyond 6m (100% with Blackblooded for 19, if that omen works on quivers: its text says "Weapon or Jewellery", so check first) | 33% |
| Boots, open prefix | Preserved Rib | 5 | good movement speed | 15% |

"Good" means mod level 55 or higher. Chances treat each lich's mods as equally likely; other rolls use Craft of Exile
weights. Both are estimates. The amulet row also needs no other "level of all skills" mod of the same group. If
**both** sides have room, add a Necromancy omen (Dextral 85, Sinistral 108), which removes most of the profit.

How to search on the trade site: item class, rare, not corrupted, item level 65 or higher, "Empty Prefix Modifiers: 1"
and "Empty Suffix Modifiers: 0" (or the reverse), plus the mods you want. Skip items that already have a desecrated
mod: only one is allowed. Then search the finished version for the sale price.

Go or no-go: `python3 -I scripts/finish.py "<base>" 82 prefix --want "<text>" --buy <price> --miss <resale after a miss>`
compares all orbs, bones and omens and prints the sale price you need to break even. Example: base 100, resale after a
miss 50, chance 67%, cost 4: break even at about 130.

Preserved bones win nearly every comparison. Ancient bones (651 to 2,643) and Perfect Exalted Orbs (882) only
pay on items worth many divines.

## 3. Replace one junk mod with a guaranteed one

Buy a rare whose prefixes (or suffixes) are good and whose other side holds **only one mod, and it is junk**. The
Crystallisation omen forces the removal onto that side, so the outcome is fixed.

| Buy | Finish with | Cost | Result |
| --- | --- | --- | --- |
| Staff or wand, one junk prefix, good suffixes, no spell level mod | Perfect Essence of Sorcery + Sinistral Crystallisation | 64 | +3 (staff) or +2 (wand) to all spell skills |
| Two-hand weapon, three strong prefixes, one junk suffix | Perfect Essence of Battle + Dextral Crystallisation | 137 | +3 to all attack skills (+2 one-hand) |
| Boots, one junk suffix | Mystic Alloy + Dextral Crystallisation | 119 | +10-15 Spirit |
| Gear with one good-tier fire, cold or lightning resistance | Void Flux | 44 | that resistance becomes chaos resistance |
| Weapon with strong but mixed elemental damage | Breath of Aldur rune | 3 | all elemental damage becomes cold; uses a socket |

Sale prices for these are not checked. Search the item before and after, and craft only when the gap is above the cost.

## 4. Currency-only trades

- Forgemaster's Bench: 3 Concentrated Liquid Suffering (381.5 each) make 1 Concentrated Liquid Isolation (1,211):
  +66 ex, about 6%. Safe and liquid, but needs over 3 divines each time.
- Masterwork Rune (261) upgrades a Greater rune (1 to 5) to Perfect inside the item, against about 640 to buy a Perfect
  rune. Not a flip, but it saves over a divine when finishing an item.

## Checked list

Pick up here. Status: **good** = numbers work, sale speed untested; **open** = needs the trade site or missing odds;
**no** = rejected at these prices.

| Idea | Status | Why, or what is missing |
| --- | --- | --- |
| Forging uniques, 300 of 311 recipes priced | good | Sale speed is untested; 10 have no price for one version |
| Forged uniques with under 20 listings (Pragmatism, Abyssus, Perfidy, Snakebite, Trampletoe) | open | Large gaps, but too few copies to trust, or the plain copy costs over 2 divines |
| Tabula Rasa forge | no | 1,078 ex of materials, 22 copies, price down 60% in a week |
| Bone and lich omen finishes (section 2) | open | Odds done; need base and sale prices |
| Perfect essence and alloy finishes (section 3) | open | Outcome fixed; need base and sale prices |
| Swift Alloy on rings and gloves, Transcendent on caster weapons, Sovereign on jewellery | open | Cost 13 to 100 plus omen; need prices |
| Bloodvial of Komaki on crossbows (1 in 3 for Ice Fragments), Rithva on rings (1 in 5 for reservation) | open | Odds are from one guide and assume equal weights |
| Basic Forgemarks (1 to 8 ex) on rares with one junk mod | open | The mark rolls the full pool at any tier, so most results are poor. Once per item |
| Greater and Perfect Forgemarks (126 to 2,244) | no | Too expensive for one random mod |
| Desecrated jewels: Preserved Cranium + Omen of Putrefaction | open | 95 ex per try now; old profit reports were at 15 to 20 ex |
| Gold rings with rarity (Essence of Opulence, catalysts, bone) | open | Several random steps; good magic rings are an early exit |
| Orb of Chance + Omen of the Ancients | open | 23 ex per try for a random unique of the class; drop weights unknown |
| +3 skill amulets, removing desecrated mods with Omen of Light | no | Omen of Light is 6,874 ex |
| Annulment, Erasure and Whittling omens | no | 2,000 to 2,700 ex each |
| Fracturing Orb crafts | no | 1,526 ex for a 1 in 4 hit |
| Three runes to one | no | Loses money at every tier |
| Making Perfect runes and extracting them | no | Extraction costs 816; pays only with three sockets, and unverified |
| Vaal Cultivation Orb, sanctifying, corrupting | no | Odds unknown or a pure gamble |

Demand clues used (12 to 17 December): Master at Arms, Infiltrator, Acolyte of Chayula and Assassin are the most played;
top skills include Charged Slash, Freezing Trap, Cyclone, Ice Shot and Permafrost Bolts; top weapons are two-hand
swords, dual daggers and bows. So traps, daggers, two-hand swords, bows and quivers come first in section 2.

## Guides used

- https://dadsofexile.com/runeforging (27 Dec 2026; independently lists Treefingers, Greentusk and Chernobog's Pillar as profitable, and warns that asking is not selling)
- https://conquestcapped.com/guides/path-of-exile-2/runeforging/ and `/fractured-reforging/`, `/weapon-crafting/` (27 Dec 2026)
- https://cfnboost.com/blog/path-of-exile-2/guides/poe-2-runeforging-guide (27 Dec 2026)
- https://poe2crafting.com/guides/poe2-reforging-bench-forgemarks (Bloodvial pools)
- https://bugfree.gg/guides/poe2-crafting-tricks-1-0 and https://guides-factory.com/guides/poe2-ring-crafting-guide
- https://ninthskygames.com and https://mgn.gg/poe2/poe-ninja (most played builds)
