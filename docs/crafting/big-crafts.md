---
verified_patch: 1.0.1 (data 1.0.1.2.2, prices of 2026-12-28 21:50 to 22:15 UTC, 1 divine = 357 exalted = 20 chaos)
confidence: recipes from game text and one guide that uses the same omen step; weights are Craft of Exile estimates; every price is an asking price; nobody here has made one yet
sources: data/items/currency.jsonl, data/items/essences.jsonl, data/mods/mods.jsonl, scripts/odds.py, data/market/, poe.ninja builds, pathofexile.com/trade2, guides listed at the end
---
# Big crafts for popular builds

Bigger, riskier crafts than `profit-crafts.md`. Each one ends with a **guaranteed** modifier, so the only gamble is which
old modifier it replaces. Prices in exalted (ex), instant buyout, not corrupted, cheapest listings first. Each craft must
pass the demand rule in `finding-crafts.md`, including its one and two day sales check, which is **still to do** for all three.

## Shortlist

| Craft | Build that wants it | You pay | Finished ones ask | Outcome |
| --- | --- | --- | --- | --- |
| 1. Melee gloves + Essence of Horror | Master at Arms 23% of characters, 96% of them wear rare gloves | 3,700 to 5,850 | 6,426, then 10,710 to 17,136 | fixed, with the right base |
| 2. Physical dagger + Perfect Essence of Battle | Dual daggers 9%, 99% wear a rare dagger, 41% deal physical | about 750 | 2,142 to 2,856 | fixed or 67% |
| 3. Attack ring + Swift Alloy | Attack builds: dual two-hand swords 15%, bows 11%; 97% of all characters wear a rare ring | 25 to 50 | 270 to 714 | fixed |

Order: make **one** ring first. It costs next to nothing and proves the side rule below. Then a dagger, then gloves.

## The rule behind all three

- An essence or alloy removes one random modifier, then adds its own (`CurrencyPerfectEssenceAttack`,
  `CurrencyCorruptedEssenceHorror`, `CurrencyVerisiumAlloy5`). All three used here add a **suffix**.
- **Suffixes full (3):** a suffix has to go. Three junk suffixes means nothing useful can be lost, and no omen is needed.
- **A suffix open:** use Omen of Sinistral Crystallisation. It removes only a prefix, and the new modifier goes into the open
  suffix. Good suffixes are safe.
- **Fractured modifiers cannot be removed.** A fractured junk suffix is a trap: the essence then has to take one of the good
  ones. Exclude fractured items, unless the fractured modifier is the good one.
- **One crafted modifier per item.** Exclude items that already have one (trade filter "# Crafted Modifiers", as a "not" group).

## 1. Melee gloves with Essence of Horror

Target: +2 to Level of all Melee Skills, 11% or more attack speed, and Horror (60% increased effect of Socketed Augment Items,
`EssenceLocalRuneAndSoulCoreEffect1`). Two of the strongest Master at Arms characters checked wear this. Attack speed
makes the price: without it, gloves with +2 melee, Horror and two flat damage modifiers ask only 357 to 1,785.

[Finished ones](https://www.pathofexile.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/H4sIAAAAAAAAA3WQ0QrCMAxF_yXPImuVufkrIiNuUQrVjjQVx-i_m7mXDfWtzcm9uckIUVBShOMIoRcXHnCESG1ivHiCvPlwxacRZOhJKT462MDVeSGegeu0TK_eu9bJdhI0tqhMbarS1urxs0PpYV9btXqiTzQFuDudbvMfQVmZ3c4W-8OXxJicz_m8CDWHbRb_xbNFoVvgYbUz8j0k3t58eFKc9mZkJ-seLelJNJ-Oje0_98CceqFuJb2ijx9tzm_1AUN-cwEAAA): 6,426 / 10,710 / 12,495 / 14,280 / 16,422 / 17,136 (228 listed). With two flat damage
modifiers: 12,495 / 17,850 / 21,420 / 22,134.

| Route | Buy | Then | Total | Chance |
| --- | --- | --- | --- | --- |
| **A (best)** | [+2 melee, 11%+ attack speed, an open suffix, nothing crafted](https://www.pathofexile.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/H4sIAAAAAAAAA3VR4cqDMAx8l_4WmW5sulcZo3SajkK1JU3HRPruX5wfTJn-apvLXXK9UQRSFIO4jsJ5Mq4XVxGgiageFkTKPjjDt1HQ4IFR1bciE9pYApwB03IZ3t6axlA-EWRdVJdTXXLjS9kIk3xnWLtMKdsknKvieCwPp8sPpSi-HB8gti6fD9nH7gEonZbQeRpkiFqbt-xcG35VUrpPMv8mekdbJvb0G1SaoN2V3vZUHqqCP-Jc1oKH3xfz5j3k4r24Norg6XBYZaKwcxHzp3UvCFMuqNDQuodLHBlvw3uFZk_dIUbPZlZUrWz4cFP6A4uHLWETAgAA): 3,213 / 3,570 / 4,998 / 5,355 (96 listed) | Omen of Sinistral Crystallisation (62) + Essence of Horror (428) | 3,700 to 5,850 | both good suffixes always stay; one random prefix is lost |
| B | [+2 melee fractured, attack speed, third suffix junk and **not** fractured](https://www.pathofexile.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/H4sIAAAAAAAAA3WR0Q7CIAxF_4XnZZHN6OavGEMQiiFhYylgNAv_budM3KJ7Atqe21s6shBlTIGdRuaHaH3PTiyASiivDlgu3nlKn0cWnwNQVvaaFcxYFwHnhNUUNihVTAi6nAjR8ua4byuqvEuXYNLvLIlXORcfAh6Ds8rGGTg0vK6r3f74g3D-ZYYASftyPkSfuiug8EaEZIx9iM7r8MPXOV8mgY__3sd__reUFUoTQf-X5lvTVLuG0xccqpZR88ui3-xDLN6Lq5IRbh6fq3VI7HzC8ub8HcK0EpRo47qGQrQtckO-gtpS94hpoGFWqJEuvNmcX9xU3ogOAgAA): 3,570 / 4,641 / 4,998 | Omen of Dextral Crystallisation (101) + Horror (428) | 4,100 and up | 50% |
| C | [Nothing fractured, third suffix junk](https://www.pathofexile.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/H4sIAAAAAAAAA41S246DIBD9F55Nw03U_sqmMRShIVExAzRtGv692G6ymmq2T8CcC4dhHsgHGaJHxwdyU7BuREfktYogz71GqXjhGf55oHCfdEbl2KECGdsHDW_Adrmsb1NvlQ2HWdA2pK54QzPxKvuoZ_vBZm-aUrEpEDVhjGJefUgI-dNMXsfOHd5LO8bhrKF1pvXRGHtrB9f5Dz1L6TQb_MYfXdiKv-esQJqgu23rL5IZkCpE-MJh3Q-Ka5KbKGiDVvGVi2PYsPn3RxhmtGywqGu0cyUpK0YYrgTfY3AsKiwop7sMUpWc87IsxRz7tEj1fkG7OC-2SgZ9cXBfjaGEwUU4XHp31X4eRZBgw5qTS3lKcxNzH7zac3cAccq_uJIa2fuXNqUni7nJuQYDAAA): 3,213 / 3,570 (889 listed) | the same as B | 3,740 and up | 33% |

In B and C all suffixes are full, so by the rule above a suffix goes anyway. The omen (101) is only insurance until the ring
test has shown that no prefix is touched.

**Test route A first for about 85 ex:** take a cheap ring with a junk prefix and an open suffix, activate Sinistral
Crystallisation (62), use a Swift Alloy (13). If a prefix disappears and the attack speed lands in the open suffix, it works for Horror too.

**After Horror (route A).** The lost prefix leaves an open slot. Use a Preserved Rib (6 ex) and pick one of its three choices:

| Prefixes left | Chance that a choice is flat damage | flat damage of mod level 33+ |
| --- | --- | --- |
| Life only | 83% | 59% |
| One flat damage + life | 78% | 53% |
| One flat damage | 69% | 46% |
| Two flat damage | 47% | 31% |

This needs an item without a desecrated modifier. A Greater Exalted Orb instead gives flat damage in 29 to 38%.

**When it goes wrong**

- Route A, a good prefix is lost: refill it with the bone. No good choice: take life or accuracy and list it; the cheapest finished
  gloves have a single flat modifier.
- Route B, attack speed is lost: it becomes "+2 melee, Horror" at 357 to 1,785. That is a loss of about 2,500 to 3,700.
- Route C, +2 melee is lost: 180 to 714.
- Average result if the good one sells at 10,000: B gains about 1,250, C about breaks even. At 6,400 both lose money. **So use B
  only for a pair with two flat modifiers, and skip C.**
- No base under about 5,400 for route A: wait. The buying price is the profit.

**Cheap lottery.** Gloves with +2 melee, two flat damage and an open suffix cost 90 to 180. A Preserved Rib on the open
suffix offers 11%+ attack speed in about 3% of tries. That is about 3,400 ex per hit, the price of a ready base, so it only makes sense as
a gamble with small stakes.

## 2. Physical dagger with Perfect Essence of Battle

Adds +2 to Level of all Attack Skills (`EssenceAttackSkillLevel1H1`) for 34 ex.

- **Buy:** [400+ physical DPS, three suffixes, no +level, nothing crafted, nothing fractured](https://www.pathofexile.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/H4sIAAAAAAAAA4VR0W6EIBD8F56N0Wpj736luRAOFkOiQJflehfDvxdrc9VEW16AnZ3ZmezEAgmKgZ0n5jwZZ9mZBZARxXUAlopvPMPvE6OHh4wKq1jBtBkIcAGMymUfICpXLhe3cbwCcqd5iFqbOx-dCpl2E0OEedho8qQmpUsqnsrW0Z4y3P1gpKFytsKbqnmt26rpOjZTdzpO9VvXnl5-4SNrEoUmUPve6vQvX6OQFPEPhUu6rAItQfnqv3pKQdA7fGw28QnCO1sq0feA8zZQoKFtTy7lRWW3eWqQR-oOMfocdkPVYgg_XPiIxo9g6UDAKx-eydqqSvP5Ak3hUBE-AgAA): 714 / 714 / 1,785 / 2,142
  (135 listed). Physical DPS includes attack speed.
- **Best base:** three junk suffixes. One Honed Dagger (407, junk: life on kill, +1 Shade, Shade duration) asked 714. The
  outcome is fixed. The next one without attack speed asked 5,355, so this is a one-off to watch for.
- **Next best:** attack speed and two junk suffixes: 67% to keep the speed. Losing it takes a 424 dagger to about 360.
- **Result:** [400+ with +2](https://www.pathofexile.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/H4sIAAAAAAAAA3WP3QqDMAyF3yXXMtzcEHyVIZLZKIFquzbdD9J3X51j6IW9SnNyvpxM4AUleKgmMFbYjFCBpzY4vGmCmH31JF8nkLelpOKoIIOOtZBbBFapTS-ruWU5zIamyIvL8ZwXZZlmH6gDzRsGTvhTjHWsV4SF3Kz-q7JFod649ybgk9Ca8aCw78nNIR06lu1MaqX8MYkD-3aPbpwLVkhtrB1q__PSPbAdaJQdgFXW_y8753mc3wdp1LrKVQEAAA) asks 2,142 five times, then 2,499 / 2,856 (1,909 listed); 440+ asks 3,213 and up.
- **On a miss:** 340+ with +2 asks 270 to 714, so about 750 in and 350 back. Average with attack speed: about +770.
- **Do not pay more than about 1,200** for a base with attack speed or 1,700 for a fixed one.

## 3. Attack ring with Swift Alloy

Adds 7 to 9% attack speed, which rings cannot roll naturally, for 13 ex.

- **Buy:** [three flat attack damage modifiers, two of them high, three suffixes, nothing crafted or fractured](https://www.pathofexile.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/H4sIAAAAAAAAA5WT3YqDMBCF3yXXIjF_un2VRSSNSQmokfwsLZJ331gvVlEre2XMzHfmnMBMwHnugwO3CZjRazOAG3BSBMvvnQQxe9dT-XsC_jXKVBUmDB5k4Id3Qc5crxOEUqvSnZd2adZtapXPsdNC-3wWaTDEiH5BVlU7uihjzA6hgpa4wLBkZD_yFCKQlZAhgg4gdDqppIQQSinbQyzGesY-PgH-1xNc570Od51kY5sPLTiwODoZWpMvn2YI_V3axqjGBaX0s-lN6w6ybpQH44-Ut7ZYVWCMICn_fJ-NFpYrL9vj2UW85JXlwgf7QaGO9crwEqRZ_a-Ognv5MPa12REuhHQu3eZWD495USy32m-b0lXaoWQ3jXXiTN5YG8aUdoMq3rk3G-Mv49GM66QDAAA): 10 / 18 / 18 / 36 / 54
  (4,546 listed). "High" = average of 17 physical, 27 fire, 22 cold or 26 lightning.
- **Which damage:** fire and cold for bows (85% and 70% of them use it), physical for two-hand swords (94%).
- **Which suffixes:** all three junk (cast speed, mana regeneration, light radius), or one resistance and two junk for a 67% chance at more.
- **Result:** [the same ring with attack speed](https://www.pathofexile.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/H4sIAAAAAAAAA5WS3WrDMAyF30XXofjfWV9llOI5bjF4SbCdshL87lVa6JJlodudraNPRxIaIWWThwT7Ebo--66FPSRnh2g-goNS3XWU30fI196hatoGKjj5kF18CL7BsPvqg7c-7ybgqGrKOSNCQzmU6snabmgz0hcTBjd5fno05OVlPU44k29E1TVM5X7JoFJzyolWYitDEKWJYoJtZlAthRBSSvWXttm_2v5JU11eT7Ky3IRmw60gtun0Pe8KUgVXcJhN-NjGcfafPa3J7tzF6-KOjLUuJYzuom_P0zFFE31eJmEI7ww7RN9kt8p3MQ59ds0CPZmQ7mwpN9MeF2LIAgAA) asks 270 / 357 / 357 / 357 / 714 (1,789 listed).
- **On a miss:** no miss with three junk suffixes. With a resistance lost, it is the plain result.
- Three high flat modifiers: the base already asks 2,142 and the finished ring 2,856. Skip.

## Checked and rejected

| Idea | Why not |
| --- | --- |
| Two-hand sword + Perfect Essence of Battle (+3) | 600+ DPS bases with three usable suffixes ask 714 / 1,428 / 1,428, finished ones only 1,071 to 1,428. At 640+ the base asks 5,355, a finished 650+ asks 2,142. The cheap ones are cheap because their suffixes are fractured. **Buying a finished one is the better deal** |
| Physical bow + the same essence (+2) | 450+ DPS: base 1,071, finished 1,071. 500+: base 7,140, finished 3,570 |
| Bone on a finished +3 sword with an open prefix | A 500 DPS Greatsword reaches 600 in about 7% and 650 in 1 to 2%; only 23 such swords are listed, mostly 1,785 and up |
| Two-hand sword or bow from a magic base | T3 increased physical reaches 600 (sword) in 10% and 450 (bow) in 1% of simulated tries, at 350 ex per sword try |
| +3 melee amulet with Spirit | +3 melee is 0.1 to 0.3% per slam, 40+ Spirit 1.3 to 2.5%. Buy it |
| Boots with Essence of Horror | Finished ones ask 54 to 357, below the 428 for the essence |
| Belts with Bloodvial of Sevira (ring bonus) | Finished ones ask 36 to 90; the vial costs 90 for a 1 in 8 |
| Ruby with increased effect of prefixes and Maximum Rage | Potent Liquid Ferocity is 1,117; the result asks 180 to 1,785 |
| Rithva ring for reservation efficiency | 1 in 5 (equal weights assumed) at 22 ex; plain ones ask 54 to 180. A small gamble, not a big craft |

Sword odds use two-hand mace weights, since Craft of Exile has none for swords.

## Sales check

Of the 20 cheapest finished listings, none was gone after 17 minutes (gloves), 14 (daggers) and 12 (rings). That says
nothing yet about items at this price. Listing ages are 0 to 32 hours for the ten cheapest gloves. Two of 20 swords with 650+ DPS and +3 went
within 6 minutes, so expensive Master at Arms gear does move.

Do the one and two day check before spending on gloves: the listings are remembered in Eric's Chrome, in the trade site's own storage, as
`bigCraftWatch` (name, time and listing ids). Fetch the ids as `tradeGone` does and count `gone`. None gone in two days = do not make it.

## Guides and pages used

- Mobalytics, "cast speed blood mage gloves" (December 2025), step 5.2: Sinistral Crystallisation to place Horror in an open suffix
- https://poe2crafting.com/guides/poe2-reforging-bench-forgemarks (Bloodvial pools)
- poe2db.tw pages for the forgemarks (item level limits) and poe.ninja builds, level 85+, 2026-12-28
