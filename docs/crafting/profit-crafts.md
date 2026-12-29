---
verified_patch: 1.0.1 (data 1.0.1.2.2, prices of 2026-12-28 20:00 UTC, 1 divine = 357 exalted = 20 chaos, 1 chaos = 18 exalted)
confidence: recipes, costs and item rules from game data, poe2db and the wiki; jewel, amulet and forged-unique prices read on the trade site (instant buyout, not corrupted); asking prices, with a small sales check
sources: scripts/forging.py, scripts/finish.py, scripts/trade.js, data/items/unique-forging.jsonl, data/market/, sources/patch-notes/1.0.1.md, poe2wiki.net "Liquid emotion", poe.ninja builds, guides listed at the end
---
# Profit crafts: buy something half finished, finish it, sell it

This page is the result list. How to find new ones: [finding-crafts.md](finding-crafts.md).

Index of crafts that look profitable, and a list of everything already checked. Prices in exalted (ex) unless noted.
Refresh before acting: `python3 -I scripts/prices.py`, then the searches and commands below.

**What "profit" means here.** Every price is what sellers ask. So: make **one**, list it under the cheapest live
copy, and repeat only what sells within a day. "Sales check" means: remember the ten cheapest listings, look again
later, count how many are gone (`tradeWatch` and `tradeGone` in `scripts/trade.js`). Gone can also mean taken down,
and the window here was only 5 to 25 minutes, so it is a hint, not proof. Buying also costs a gold fee.

## 1. Finish a jewel with a Liquid Emotion (best find)

Why jewels: 75% of ladder characters use a rare jewel, most of them several. The largest group plays melee swords
with Rage (Master at Arms 23%, dual two-hand swords 15%, Berserk 25%, the Rage III support 38%; poe.ninja, 248,336
characters of level 85 or higher, 2026-12-28). So Rage jewels are what they look for.

How it works: a Liquid Emotion removes one random modifier from a rare jewel and adds one **guaranteed** crafted
modifier (`data/items/currency.jsonl` `DistilledEmotion7`). A rare jewel holds 2 prefixes and 2 suffixes. If both
suffixes are taken and the new modifier is a suffix, a suffix has to go. So **two junk suffixes = the result is fixed**;
one good and one junk suffix = 50% to lose the good one. This side rule is documented for Perfect Essences and the wiki
calls emotions similar, so confirm it once on a cheap jewel before spending divines (`docs/known-gaps.md`).

Rules: only one crafted modifier per item, so skip jewels that already have one. If a jewel has an open slot on the side
you are replacing, fill it with an Exalted Orb first. Not corrupted. "Good prefix" below = increased Global Physical,
Attack, Melee or Sword damage.

**Eric made and sold some of these on 2026-12-28: "it works".** Start with A, pair Attack + Melee. It is cheap, the result is fixed if the side rule holds, and copies disappeared from the site while we watched.

| # | Buy | Add | Total cost | Result, asking price | Sales check and notes |
| --- | --- | --- | --- | --- | --- |
| A | Ruby: **two** good prefixes, two junk suffixes, nothing crafted, 1 to 2 chaos, 10,000+ listed ([search](https://www.pathofexile.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/H4sIAAAAAAAAA41S226EIBT8F57NBsUb-xl93RiDcGxoVAyXdo3x34t120irbZ-AOXPmzJAzI2OZdQZdZ6RGK9WArsgAd5o1HaAlQnYawWNPrplQ9MH25Nv8ibNBeLiVnQW9FaTw8GjACXXZjnpwfQO6Vm1tXNvKe90rYXzbK-scrKN76ecmyxL90T5q-K29WgUexrhygz0gHZiF-9hJLu1lTVeXBGeYUoq-3IT1mMQ4pmlK8zNGUqYkidMsLk81ME5InpCCoMD0oOzRb36TLzAleVFk6Zl8immWF3GeFf-S55q1FsR5vIDw83-C8lH4cMAu-7HCLl-1VDvDW5B6995dObPwrPQUrPILvEG3rrFmWtqw5iG_4X7p_GoYfqaqtHaj9xa0tqwzj16rmTi2dKs84R0QC7SVYQMAAA)) | Liquid Despair (42): "Gain 1 Rage on Melee Hit", suffix | 60 to 80 | 10 to 12 chaos = 180 to 215 ([search](https://www.pathofexile.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/H4sIAAAAAAAAA4VR3WrDIBR-F6_D8DfGPsZuSyjW2OGwMZjjthB895m2Gwk09E6_v_MdzoxG0JBGdJhRGMCFHh3QaE2K-uwtyhWCabAFe0_nCVU3dREf5z9c912BL86DjXfCdQW2P4N3xsHbYjhRiRWrpRQc5TZX_2YTUg_F_qV9skuFqyvzaX4Z2DAssFIKLWFPeMIIJopzVe8paMMZJVyQZjcDY8pqyiTblu4DvN6YYyVqSWohd-NJQwQmfCnQ5naVeJ90Wv1XT6PBfoQ4bQ72ab-tX44VdXSw5QpU7pgLeXWj2UsNMaYBbLexXrQfH16Iunte6dgWwS_8Z3uKRwIAAA)) | 5 of the 8 cheapest (5 to 10 chaos) gone in under 20 minutes; of 50 at 5 to 15 chaos, 1 more in the next 5. 3,433 listed, so do not list above 12 chaos. About +100 at 10 chaos |
| B | Ruby: +1 Maximum Rage, **one** good prefix, two junk suffixes, nothing crafted, up to 16 chaos ([search](https://www.pathofexile.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/H4sIAAAAAAAAA41Sy26DMBD8F5-jyMYQIJ_Ra4SQA0vlimDLjzQI5d-7NFTFCZSejHdnhpn1DsQ64bwlx4Eo7aTqyJFYqLwR5xbIfUdcrwFrb_7ck903GsGn4acuuhrLjWwdmEdD1liGm25lJd1-JJSMZSyhLGYZKk4IbcHXav84ys5fzmBK1ZTWN428lRdVWxS-itbDaO4i0Vl036RrA3_Ri1Fgsl4p37kXELtvxsk4TWie579hnuJyRlkex_lhDRFlMY9YnMwH8qRBacQPEU85CUx3ym3PO0ppzg9pmsT_IldGNA7q9bcKAQvpAsDreIL2UvbwB0H0Ymb4EaSc3WeflXDwrkwfrPIHfEI7rrERRrqwhyXccFwpfHhbrakqY7xGbwG1Ea2duM6IetnSqUDAF_9f2i1hAwAA)) | Liquid Despair (42) | 115 to 330 | 55 to 70 chaos = 980 to 1,250 ([search](https://www.pathofexile.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/H4sIAAAAAAAAA4WR3W7DIAyF34XrasKB_NDH2G0VVZTQiYkmEZhuUZR3n1k7KZEa7Q6Oj30-2TOLqDFFdpzZMKIbenZk0ZoU9MVbthwYTqMl7T1dJnb4dZP5NP_puu9IvjqPNjwKriPZfo_eGYdvueEM0EDJQUJDE186iporUdV1KdnSZs9zvBlSjxRw1z7ZDHlzRAjLv5GN4CVXSu0FggAOSkpV7SI1UhQgy31o4LwQVSFqkaHbFdOD_7z6r55Go_0YwrTZ-af9sj7vO-jgcFsjiU6xUPHmotmbOoSQRrTdpvWqfXz2YtDda6RTS4YfuQzxewoCAAA)) | 3 of the 30 cheapest gone in 7 minutes, all three freshly listed (1 divine, 80 chaos, 3 divine). The rest did not move, some at 64 to 72 chaos for 20 hours. 630 listed |
| C | The same with **+2** Maximum Rage, 16 chaos to 1 divine ([search](https://www.pathofexile.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/H4sIAAAAAAAAA51S226DMAz9lzyjKiFQSD9jrxWKUjBTJkpQLlurin-fGawia7tOeyLY59jn2L4Q55UPjuwuxAxem57siIM6WHXogIwJ8ecBMPYSDmeSfKERvL98x1XfYLjVnQc7J3SDYTgNna6130wEyVjJcsoyViL2XXUBpn5Hjc3ScUwWzuAgNGYzf2Qfjgew0rTShbbVJ3k0jfsPfbDwG72aCixmahN6fwNi41ODJac5FUKQq5ofA-CMMpFlYvsIkZYZT1mW44ge1aA05duUF5xEonvjn28gLajg26LIsz-Ra6taD83N9q7SYsAddxHgdjxR-p73uEFkvVoJno3I1f_qWSsPr8aeo-N-gw_opsO2ymof5zCEN48nhYt39aOqxtowoLaI2qrOLVxvVXNf0r5CwCe4nVpacwMAAA)) | Liquid Despair (42) | 330 to 400 | 3 to 4 divine = 1,070 to 1,430 | 422 finished ones listed. Few cheap bases |
| D | Ruby: two good prefixes, +1% maximum Fire Resistance, one junk suffix, 1 to 3 chaos | Liquid Despair (42) | 60 to 95 | 50%: 1 to 2 divine; 50%: result A | 49 finished ones listed, none of the ten cheapest gone in 20 minutes, some two days old |
| E | Emerald: two of bow, projectile, attack or rare/unique damage, +1% maximum Lightning Resistance, one junk suffix, 10 ex to 1 chaos ([search](https://www.pathofexile.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/H4sIAAAAAAAAA4VRS27DIBC9C-soMvhHsu8pIgsRM66osLFgaBNZvnuhdtW4ipUV8H7zxEzEo8TgyXkidkRtB3ImHtrg5NUAmQ8E7yNE7K0HJ40ihx9D1F-mX0oOCe60QXALoVWE4TYa3Wo8JoOgGaV1lbGSxtBVMXoIyh6XQwyhv4ITthM-dJ2-id4qH4M_pQmQ-vU6lmPz3KSAdXZrw4BPRC_7FJRzfipip78-_xrz_JTVVVXUewrGi5zRoqR8P6NkvGYZz8mm9mDx9ZdVnOY5y9L8Zm4e5EuMeHg_XFuJ8G7dfbPRD_gCk7bppNO45SIUFz1Hste-3Uu1zoURQW2snTR-9aKT6nmlSxMF3waFJeRoAgAA)) | Liquid Paranoia (10): attack speed, suffix | 20 to 30 | 50%: 1 divine ([search](https://www.pathofexile.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/H4sIAAAAAAAAA4VRy26DMBD8F5-jyi_Ayb1fEaHIhU3lymBk1m0jxL9nnaQSSKDe7JnZmfF6YiNaTCM7TSwM6ELPTmyEJkX74YHNB4a3AQh77yBa37LDY4D05-mPsn2Gr84jxCfhWoLhd_CucfiWBy6CC1GVXBaCTDcVpRFKSa4rNtdZ8nJvQuqR_L-tT5Brdo46yvnfRC2MMUdNqXuJwqgjr8oyR24rpNFKCl0Is-9RSFNJblSuXS9aPV9wWdwXx8YifIZ4W-39C37A551HGx2uOYLoO2YiOzc2e64hxjQgtKvRq_XjaxajbbcrnWsS3AFmw5yoDgIAAA)); 50%: 3 to 9 chaos | Cheapest entry. The good result has 23 listings, none gone; of the other result 1 in 8 went |
| F | Ruby: natural Rage on Melee Hit, one good and one junk prefix, two suffixes, 5 ex to 2 chaos | Concentrated Liquid Suffering (378): +1 or +2 Maximum Rage, prefix | 385 to 415 | 50%: 69 chaos to 4 divine = 1,235 to 1,430; 50%: 10 chaos | About +150 per try at 25% under asking. More risk than B for less profit |

**Row A by pair of prefixes** (trade site, 2026-12-28 20:22 UTC, chaos; the pair decides the price). Filter: count group, minimum 2 of
"#% increased Global Physical Damage", "#% increased Attack Damage", "#% increased Melee Damage", "#% increased Damage with
Swords"; "# Suffix Modifiers" minimum 2; not "Gain # Rage on Melee Hit". Add 2.4 chaos for Liquid Despair.

| Pair | Base | Finished, ten cheapest | Finished ones listed |
| --- | --- | --- | --- |
| Attack + Melee (best ratio) | 1 to 3 | 13 to 25, mostly 20+ | 556 |
| Swords + Melee (best profit) | 7 to 10 | 37 to 40 | 551 |
| Swords + Attack | 5 to 8 | 19 to 20 | 554 |
| Swords + Global Physical | 0.6 to 1 | 12 to 25 | 464 |
| Global Physical + Attack | 1 | 2 to 13 | 573 |
| Global Physical + Melee | 0.5 to 1 | 11 to 14 | 792 |

**Second scan, 2026-12-28 about 21:38 UTC, in ex** (`data/market/craft-scan.jsonl`, keys `melee-rage: ...`). "Max Rage" = +1 or
+2 Maximum Rage (rows B and C). The sales check was after only 5 to 7 minutes, so it says little.

| Pair | Base (3rd cheapest) | Finished (3rd and 5th cheapest) | Finished ones listed | Gone |
| --- | --- | --- | --- | --- |
| Global Physical + Max Rage (cheapest way into B) | 179, first two 36 and 89 | 983, 1,071 | 197 | 0 of 20 |
| Swords + Max Rage | 894, first two 268 and 357 | 1,428, 2,141 | 173 | 1 of 20 |
| Swords + Melee | 179 | 626, 715 | 549 | 1 of 20 |
| Attack + Melee | 36 | 358, 447 | 573 | 1 of 20 |
| Swords + Global Physical | 12 | 375, 357 | 484 | 1 of 20 |
| Swords + Attack | 89 | 358, 393 | 527 | 1 of 20 |

Melee + Max Rage (base 714 or more) and Attack + Max Rage (base 1,785) leave too little for the money at risk.

**Bow jewels: Emerald + Liquid Paranoia** (10 ex, adds attack speed as a suffix; scan of 2026-12-28 20:55 UTC, sales check
about 45 minutes later, `data/market/craft-scan.jsonl`). Same method: two of the prefixes below, two junk suffixes, no attack
speed yet, nothing crafted. Prices in ex. Sorted by sales.

| Pair | Base (3rd cheapest) | Finished (5th cheapest) | Finished ones listed | Gone in 45 min |
| --- | --- | --- | --- | --- |
| Bows + Projectile | 18 | 215 | 892 | 9 of 20 |
| **Bows + Elemental** (best start) | 25 | 268 | 608 | 5 of 20 |
| Attack + Elemental (large budget) | 179 to 268 | 714 to 805 | 302 | 5 of 20 |
| Projectile + Attack | 18 | 250 | 678 | 4 of 20 |
| Bows + Attack | 54 | 340 | 555 | 3 of 20 |
| Attack + Rare and Unique | 89 | 357 | 320 | 3 of 20 |
| Projectile + Elemental | 18 | 215 | 1,065 | 2 of 20 |
| Projectile + Rare and Unique | 1 | 215 | 363 | 1 of 20 |
| Bows + Rare and Unique | 3 | 179 | 372 | 0 of 20 |

"Rare and Unique" = "#% increased Damage with Hits against Rare and Unique Enemies". Those bases are nearly free because the
finished ones hardly sell. Gone can also mean taken down or repriced.

At 25% under the cheapest asking price, B makes about 400 to 620 ex and C about 400 to 470. Cheap bases for B and C go
fast: those at 3 to 4 chaos had been listed for minutes, and by the tenth the price was 20 chaos. Use the
site's live search and stop buying above about 1 divine. The exit from a mistake in A is small, so do A two or three
times before B.

**Same method, other jewels (scan of 2026-12-29, about 11:30 UTC, in chaos).** 59 more crafts, all in
`data/market/craft-scan.jsonl`. 1 chaos = 20.64 ex, 1 divine = 17.4 chaos. Links for buying and comparing:
`python3 -I scripts/craft_scan.py links "<craft name>"` (names: `craft_scan.py list`). None of these is proven to sell yet.

| Buy (two prefixes, two junk suffixes) | Add | Total in | Finished lists for | Who wears it (poe.ninja, top characters opened) |
| --- | --- | --- | --- | --- |
| **Gamble**, see below: Ruby, Swords + Melee | Potent Ferocity (59) | 66 | 208 to 226 if it hits | Sword builds: 4 of 9 wear a Ferocity jewel |
| Ruby, Swords + Global Physical | Potent Ferocity | 60 | 122 to 174 | same |
| Ruby, Melee + Attack, or Swords + Attack, or Attack + Global Physical | Potent Ferocity | about 62 | about 174 | same |
| Emerald, Bows + Elemental | Potent Ferocity | 61 | 190 to 280 | none of 7 bow characters: skip until one is seen |
| Ruby, Attack + Elemental | Potent Melancholy (0.5) | 17 to 21 | 52 to 70 | 2 of 7 bow characters wear exactly this |
| Emerald, Attack + Elemental | Potent Melancholy | 6 to 11 | 20 to 39 | bows and daggers, partial sets |
| Emerald, Attack + Rare and Unique | Potent Melancholy | 3.5 | 17 to 50 | same, only 32 listed |
| Emerald, Ambush + Attack | Paranoia (0.5) | under 1 | 10 to 15 | Dual daggers (9%): 1 of about 8. 2 of 20 gone in 14 minutes |
| Emerald, Ambush + Rare and Unique | Paranoia | under 1 | 12 to 16 | same. 0 of 20 gone |
| Time-Lost Ruby, small passives Swords + Attack or Swords + Global Physical | Ancient Despair (1.1) | 2 to 5 | 9 to 20 divine | **none of 9** sword characters: a cheap gamble, not a plan |

- **Ferocity is not a fixed result.** On every jewel it adds either "(40-60)% increased Effect of Prefixes" as a suffix (good) or
  "Effect of Suffixes" as a prefix, which takes one of the two good prefixes (`data/mods/mods.jsonl` `CraftedJewelPrefixEffect`,
  `CraftedJewelSuffixEffect`; poe2db). One guide calls it 50/50. Eric lost 66 chaos to the bad result on 2026-12-29. Bad ones list
  at 1 to 5 chaos. At 50/50 and 10% under asking, Swords + Melee breaks even at a sale of about 8 divine, which is the cheapest
  listing; the pairs that cost about 60 and list at 122 to 174 lose or barely break even. No omen names emotions. Reported but not
  confirmed: a side with three modifiers is locked, so three prefixes would force the good result; no uncrafted Ruby with three was listed.
- **Potent Contempt** has the same two results. All other emotions in the table below have one result per jewel colour (poe2db, wiki).
- **Potent Melancholy** adds Debilitate (Ruby), Elemental Exposure (Sapphire) or Blind (Emerald) on Hit. Each works only
  with the other two jewel colours socketed, so buyers need all three. The Sapphires sell for 3 to 10: not worth it.
- After 5 to 14 minutes almost nothing had gone, which is too early to judge jewels of 1 divine and more.
- **After 75 minutes** (12:44 UTC; a small sample, 4 or 5 listings per craft matched by price and age; gone can also mean repriced):
  Ambush + Attack 2 of 5, Ambush + Rare and Unique 2 of 5: make a few, list just under the cheapest group. Ruby Attack + Elemental
  0 of 5, with a dozen or more at 52 to 70: one at most. Emerald Attack + Elemental 0 or 1 of 4, and eleven copies were newly listed at
  17 chaos: skip. Time-Lost Rage Rubies 0 of 4 (Attack) and 1 or 2 of 5 (Physical).

Emotions and what they add (wiki list, prices 2026-12-28; P = prefix, S = suffix):

| Emotion | ex | Ruby | Emerald | Sapphire |
| --- | --- | --- | --- | --- |
| Diluted Ire | 0.3 | Armour P | Evasion P | Energy Shield P |
| Guilt | 0.7 | Fire damage P | Lightning damage P | Cold damage P |
| Diluted Greed | 1.5 | Global Physical damage P | Elemental damage P | Chaos damage P |
| Envy | 4 | Mana cost paid as life S | Cooldown recovery S | Spell damage P |
| Paranoia | 10 | Attack damage P | Attack speed S | Cast speed S |
| Despair | 42 | Rage on Melee Hit S | Ailment magnitude P | Skill duration S |
| Contempt | 49 | +1 prefix or suffix allowed | same | same |
| Fear | 123 | Critical damage bonus S | same | same |
| Concentrated Suffering | 378 | +1 or +2 Maximum Rage P | Movement speed S | Area of effect P |
| Concentrated Isolation | 1,213 | Maximum resistances S | same | same |
| Potent Melancholy | 10 | Debilitate on Hit S | Blind on Hit S | Elemental Exposure on Hit S |
| Potent Ferocity | 1,220 | Effect of Prefixes S, or of Suffixes P | same | same |

The last two are from poe2db with prices of 2026-12-29. Ancient emotions do the same for Time-Lost jewels, with modifiers that
change passives in the radius. Ancient Despair on a Time-Lost Ruby: "Notable Passive Skills in Radius also grant Gain 1 Rage on Melee Hit".

Checked and rejected: finished Sapphire caster jewels sell for 1 ex to 3 chaos. Emerald with movement speed
(378 for the emotion) sells at 1 to 2 divine, too thin. Abyss jewels: a Preserved Cranium costs 89 and gives three
random choices from a large pool; a +2% attribute suffix from it adds nothing to the price of a Rage jewel.

## 2. Forge a cheap unique at the Verisium Anvil (only uniques that builds use)

Buy the plain unique, pay Verisium plus one Crest, get the Runeforged or Runemastered version, sell that. The outcome
is fixed. The doubt is demand: **many forged uniques look expensive because nobody buys them.** So compare the price
gap with how many characters wear the item (poe.ninja, share of 248,336 characters; it does not separate plain from
forged). Listings and sales check from the trade site, 2026-12-28.

| Unique | Used by | Plain + forge | Cheapest listings | Sales check | Verdict |
| --- | --- | --- | --- | --- | --- |
| Greentusk (Sanctuary Sword) | 29% | 9 + 35 = 44 | 11 to 14 chaos (197 to 250), 180 listed, first five under 30 min old | 4 of 10 gone in 17 min, 1 more of 20 in the next 5 | **Yes**, about +100 at 25% under asking |
| Chernobog's Pillar (Blacksteel Tower Shield) | 8% | 17 + 96 = 113 | 30 to 42 chaos (535 to 750), 51 listed, first four under 6 h | not checked | Yes with more budget, make one |
| Blood Price (Fierce Greathelm) | 6% | 17 + 3 = 20 | 6 to 10 chaos (107 to 180), 466 listed | 1 of 10 in 14 min | Yes, small: about +60 to 90 |
| Arvil's Wheel (Hardwood Targe) | 5% | 1 + 4 = 5 | 9 to 12 chaos (160 to 215), 39 listed, 4 to 25 h old | not checked | Nearly free to try, slow |
| Crest of Ardura (Jingling Crest Shield) | 5% | 3 + 5 = 8 | 11 to 22 chaos, 72 listed | 0 of 10 in 16 min | Nearly free to try, slow |
| Constricting Command (Viper Cap) | 10% | 54 + 72 = 126 | 1 divine and up, 74 listed, 5 to 77 h old | 0 of 10 in 14 min | Maybe, slow |
| Winter's Bite (Glass Shank) | 6% | 20 + 101 = 121 | 23 chaos to 1 divine, 65 to 71 listed | 0 of 10 in 14 min | Maybe, slow |
| Treefingers (Riveted Mitts) | 2% | 33 + 5 = 38 | 17 to 20 chaos, 47 listed, first five under 7 h | not checked | Maybe |
| Tidebreaker (Pointed Maul) | 0.3% | 3 + 96 = 99 | 15 to 30 chaos, 293 listed | 1 of 10 in 16 min | Risky, few users |
| Ironbound, Hrimnor's Hymn, Trenchtimbre | 0 to 0.6% | 7 to 18 | 5 to 20 chaos | 0 of 10 in 16 min, each | **No**, nobody wears them |

Rules: the Anvil opens with Farrow's quest The Runeseeker (act disputed, see below). The item must not be corrupted. The
Anvil shows the result, cost and level before you pay; check that the rolls you paid for stay. Forge before
adding anything that corrupts. The step cannot be undone.

**Steps, with Greentusk as the example.** Buy a plain, uncorrupted Greentusk (Sanctuary Sword, 7 to 9 ex). Buy 1,720 Verisium (32 ex)
and one Uhtred's Crest of the Chalice (2 ex) on the Currency Exchange. Put the sword in the Anvil, check that the result reads
Runeforged Sanctuary Sword, confirm, list it (12 to 14 chaos at 20:22 UTC). Only the base changes: 10-17 physical damage becomes
57-95 (`data/items/bases.jsonl` `FourOneHandSword3`, `FourOneHandSwordVerisium3`), required level 10 becomes 50. The recipe
was added in 1.0.1, so supply may still grow. Guides say corrupted, mirrored and sanctified items cannot be forged and that catalyst quality is lost.
They disagree on when unique forging opens (Act 3 after Mystic Refuge, or Act 4 in Kingsmarch).

`python3 -I scripts/forging.py profit` ranks all 311 recipes by poe.ninja prices (`--max-cost 40` for a small budget).
It knows nothing about demand: check usage on poe.ninja (Builds, Items) before trusting a row. An earlier version of this page
recommended Hrimnor's Hymn, Ironbound and Trenchtimbre from that list alone; that was wrong.

## 3. Finish a rare with a bone and a lich omen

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
| Amulet, open suffix | Preserved Collarbone + Sovereign | 39 | +1 to level of all skills (see the amulet check below) | 17% |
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

**Amulet check (trade site, 2026-12-28): about break-even, a gamble.** Base: rare amulet with 40+ Spirit, three prefixes, an open
suffix and no other "+levels" suffix: 1 to 5 ex, plenty listed. Finished with +1 to all skills: 14 to 20 chaos
(250 to 360) for the cheapest, 1 divine for most, 2,083 listed. At 1 in 6 and 39 per try the average cost is about 240 per hit,
and a bad streak of ten misses (390 ex, 16% of the time) is normal.

Preserved bones win nearly every comparison. Ancient bones (651 to 2,643) and Perfect Exalted Orbs (882) only
pay on items worth many divines.

## 4. Replace one junk mod with a guaranteed one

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

## 5. Currency-only trades

- Forgemaster's Bench: 3 Concentrated Liquid Suffering (381.5 each) make 1 Concentrated Liquid Isolation (1,211):
  +66 ex, about 6%. Safe and liquid, but needs over 3 divines each time.
- Masterwork Rune (261) upgrades a Greater rune (1 to 5) to Perfect inside the item, against about 640 to buy a Perfect
  rune. Not a flip, but it saves over a divine when finishing an item.

## Who buys it (demand rule of `finding-crafts.md`)

Shares of the 248,336 characters of level 85 or higher, poe.ninja 2026-12-28 (`docs/meta/README.md`). A share shows that
buyers exist, not that a sale is certain.

| Craft | Build that wants it | Verdict |
| --- | --- | --- |
| Rage Rubies, rows A to C | Dual two-hand swords 15%: 94% physical, 63% use Berserk, 71% wear a rare jewel | **pass**, the strongest demand found |
| Greentusk forge | Worn by 94% of the same group | **pass** |
| Bow Emeralds with Elemental, Projectile or Attack | Bow / Quiver 11%: fire 85%, cold 70%, 86% wear a rare jewel | **pass** |
| Bow Emeralds with Rare and Unique | Same group | fits, but 0 to 3 of 20 gone in 45 minutes: skip |
| Ferocity Rubies with sword or melee damage | Dual two-hand swords 15%: 4 of the 9 top characters opened wear one | demand passes, but the craft is a coin flip |
| Attack + Elemental jewels with Potent Melancholy | Bow / Quiver 11%: 2 of 7 opened wear one | **pass**, but buyers need all three colours |
| Ambush Emeralds with Paranoia | Dual daggers 9%: 1 of about 8 opened wears one | narrow |
| Time-Lost Rage Rubies | Dual two-hand swords 15%: 0 of 9 opened | not shown |
| Dagger Sapphires with Fear (crit damage) | Dual daggers 9%, but only 56% crit and 71% chaos | narrow |
| Elemental + Energy Shield Sapphires with Fear | No popular setup found that wants all three | not shown: do not make until one is found |

## Checked list

Pick up here. Status: **good** = numbers work; **open** = needs prices or missing odds;
**no** = rejected at these prices.

| Idea | Status | Why, or what is missing |
| --- | --- | --- |
| Rage Rubies with Liquid Despair (section 1, A to C) | good | Untested: whether the removal side is fixed; sales of B and C beyond half an hour |
| Ruby and Emerald budget jewels (section 1, D to F) | good | Small margins; see notes there |
| Bow Emeralds with Liquid Paranoia (section 1) | good | Bows + Elemental, Bows + Projectile, Projectile + Attack and Attack + Elemental sell; pairs with Rare and Unique hardly do. Nobody here has made one yet |
| Ferocity jewels | no | Two possible results, about 50/50: break-even at 8 divine for the best pair, a loss for the rest |
| Ambush Emeralds with Paranoia | good | Under 1 chaos in, 10 to 15 asked, 2 of 5 gone in 75 minutes. Nobody here has made one yet |
| Potent Melancholy Attack + Elemental jewels | open | Slow: 0 of 5 Rubies gone in 75 minutes; the Emerald fell to 17 chaos |
| Time-Lost Rubies with Ancient Despair (Rage) | open | 2 to 5 chaos in, 9 to 20 divine asked, but no buyer found yet |
| Time-Lost Sapphires (crit), Time-Lost Emeralds (bow), exposure Sapphires | no | Finished ones cheap (3 to 20 chaos) or listed for days |
| Sapphire with Elemental + Energy Shield + Liquid Fear | open | Cost 268, sells about 536; 4 of 20 gone in 40 minutes. Needs over 250 ex per try, and no popular build found for it yet |
| Emerald with Attack Speed + Movement Speed + Diluted Liquid Greed | no | Cost 270, asks 714, but 1 of 20 gone in 38 minutes |
| Critical-hit Rubies with Liquid Fear, six prefix pairs | no | The Fear costs 125; finished ones sell for 250 or less, so break-even at best |
| Defence jewels: Emerald with Max Lightning Res + Movement Speed, Sapphire with Max Cold Res, Cast Speed or Mana before Life | no | Either 10 to 15 finished ones listed for days, or finished ones at 54 ex or less |
| Sapphire caster jewels with Liquid Paranoia | no | Finished ones at 54 ex or less; Elemental + Energy Shield costs as much as it sells for |
| Dagger Sapphires with Liquid Fear | open | Daggers + Energy Shield: about 100 ex profit on a 126 ex cost, 2 of 20 gone in 42 minutes; other pairs less |
| Breach catalysts for quality on amulets and rings | open | Not priced: 6 to 121 ex each, several needed per item |
| Contempt jewels (+1 prefix allowed) with three good prefixes | open | Listed at 20 to 100 divine, five copies; needs many divines to try |
| +1 all skills amulets with Omen of the Sovereign | no | About break-even with high variance |
| Forging uniques, 300 of 311 recipes priced | good | Only those in the section 2 table marked yes |
| Forging Hrimnor's Hymn, Ironbound, Trenchtimbre, Rampart Raptor | no | Almost nobody uses them; listings sit for a day or more |
| Forged uniques with under 20 listings (Pragmatism, Abyssus, Perfidy, Snakebite, Trampletoe) | open | Large gaps, but too few copies to trust, or the plain copy costs over 2 divines |
| Tabula Rasa forge | no | 1,078 ex of materials, 22 copies, price down 60% in a week |
| Bone and lich omen finishes (section 3) | open | Odds done; need base and sale prices |
| Perfect essence and alloy finishes (section 4) | open | Outcome fixed; need base and sale prices |
| Swift Alloy on rings and gloves, Transcendent on caster weapons, Sovereign on jewellery | open | Cost 13 to 100 plus omen; need prices |
| Bloodvial of Komaki on crossbows (1 in 3 for Ice Fragments), Rithva on rings (1 in 5 for reservation) | open | Odds are from one guide and assume equal weights |
| Basic Forgemarks (1 to 8 ex) on rares with one junk mod | open | The mark rolls the full pool at any tier, so most results are poor. Once per item |
| Greater and Perfect Forgemarks (126 to 2,244) | no | Too expensive for one random mod |
| Abyss jewels: Preserved Cranium, with or without Omen of Putrefaction | no | 89 to 98 ex per try for random choices; +2% attribute adds nothing to a Rage jewel's price |
| Fragments (Ancient, Faded and Weathered Crisis Fragments, Breachlord Sac, Kulemak's Invitation) | no | Boss entry items at 1,078 to 2,286 ex, not crafting material |
| Gold rings with rarity (Essence of Opulence, catalysts, bone) | open | Several random steps; good magic rings are an early exit |
| Orb of Chance + Omen of the Ancients | open | 23 ex per try for a random unique of the class; drop weights unknown |
| +3 skill amulets, removing desecrated mods with Omen of Light | no | Omen of Light is 6,874 ex |
| Annulment, Erasure and Whittling omens | no | 2,000 to 2,700 ex each |
| Fracturing Orb crafts | no | 1,526 ex for a 1 in 4 hit |
| Three runes to one | no | Loses money at every tier |
| Making Perfect runes and extracting them | no | Extraction costs 816; pays only with three sockets, and unverified |
| Vaal Cultivation Orb, sanctifying, corrupting | no | Odds unknown or a pure gamble |

Demand clues used: the poe.ninja shares in section 1 and in `docs/meta/README.md` (28 December). For the bone table that
means two-hand swords, bows, quivers and daggers first.

## Guides used

- https://dadsofexile.com/runeforging (27 Dec 2026; independently lists Treefingers, Greentusk and Chernobog's Pillar as profitable, and warns that asking is not selling)
- https://conquestcapped.com/guides/path-of-exile-2/runeforging/ and `/fractured-reforging/`, `/weapon-crafting/` (27 Dec 2026)
- https://cfnboost.com/blog/path-of-exile-2/guides/poe-2-runeforging-guide (27 Dec 2026)
- https://poe2crafting.com/guides/poe2-reforging-bench-forgemarks (Bloodvial pools)
- https://bugfree.gg/guides/poe2-crafting-tricks-1-0 and https://guides-factory.com/guides/poe2-ring-crafting-guide
- https://ninthskygames.com and https://mgn.gg/poe2/poe-ninja (most played builds)
