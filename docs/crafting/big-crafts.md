---
verified_patch: 1.0.1 (data 1.0.1.2.2, prices of 2026-12-29 10:15 to 11:00 UTC unless marked, 1 divine = 357 exalted, 1 chaos = 20 exalted)
confidence: removal rules confirmed by three guides and the game text; every price is an asking price; sales of rings, daggers and gloves checked after 12 hours; nobody here has made one yet
sources: data/items/currency.jsonl, data/items/essences.jsonl, data/keywords.jsonl, data/mods/mods.jsonl, scripts/odds.py, data/market/, poe.ninja builds, poe2db.tw alloy pages, pathofexile.com/trade2, guides listed at the end
---
# Crafts for popular builds with a guaranteed last step

Each craft ends with a **guaranteed** modifier, so the only gamble is which old modifier it replaces. Prices in exalted (ex),
instant buyout, not corrupted, cheapest listings first. Each must pass the demand rule in `finding-crafts.md`.

## Shortlist

| Craft | Build that wants it | You pay | Finished ones ask | Outcome | Sold? |
| --- | --- | --- | --- | --- | --- |
| **1. Attack ring + Swift Alloy**, keeping a resistance | Attack builds: dual two-hand swords 15%, bows 11%; 97% of characters wear a rare ring | 40 to 115 | 1,071, then 1,785 four times; without the resistance 357 to 714 | 67% / 33%, both pay | 6 of 20 attack-speed rings (102 to 1,428) gone in 12 h |
| **2. Boots + Mystic Alloy** (Spirit) | Any build with Spirit skills; 83% wear rare boots, Master at Arms 95% | 40 to 120 | 714, then 1,071 to 1,785 with two resistances; 122 to 357 with one | 33% / 67%, both pay | not checked yet |
| **3. Dagger + Perfect Essence of Battle** (+2 attack skills) | Dual daggers 9%, 99% wear a rare dagger, 41% deal physical | 245 to 400 | 510 / 694 / 714 (350+ DPS) | fixed with three junk suffixes | 11 of 20 daggers with 400+ DPS and +2 gone in 12 h |
| 4. Dagger + Perfect Essence of Abrasion | the same | about 850 | 2,499 / 2,856 / 3,570, only 64 listed | fixed with junk suffixes | not known |
| 5. Melee gloves + Essence of Horror | Master at Arms 23%, 96% wear rare gloves | 5,900 to 6,700 | 10,710 twice, then 13,566 and up | fixed, minus one random prefix | 2 of 20 gone in 12 h: slow |

Order: ring, boots, dagger. Gloves only with money that can sit for days.

**Profit in chaos** (Eric wants profits in chaos; 1 divine = 17.5 chaos, 1 chaos = about 20 ex), at the cheapest asking price:

| Craft | You pay | Good result | Bad result | Average profit |
| --- | --- | --- | --- | --- |
| 1. Ring | 2 to 6 | 67%: sells 52, profit 46 to 50 | 33%: sells 17, profit 11 to 15 | +35 to 39 |
| 2. Boots | 2 to 6 | 33%: sells 35, profit 29 to 33 | 67%: sells 6, profit 0 to 4 | +10 to 14 |
| 3. Dagger, 350+ DPS | 12 to 20 | always: sells 25 to 35 | none | +5 to 23 |

## The rule behind all of them

- An essence or alloy removes one random modifier, then adds its own (`CurrencyVerisiumAlloy5` Swift, `CurrencyVerisiumAlloy8` Mystic,
  `CurrencyPerfectEssenceAttack`, `CurrencyCorruptedEssenceHorror`).
- **Side full (3):** the removal comes from the side the new modifier goes to. Three guides say so (listed below). So three junk suffixes
  means nothing useful can be lost, and no omen is needed.
- **Side open:** any modifier can go. The Crystallisation omens decide: Sinistral removes only a prefix, Dextral only a suffix.
- **Fractured modifiers cannot be removed.** A fractured junk suffix is a trap, a fractured good one is a safety net.
- **One crafted modifier per item** (`data/keywords.jsonl` `Crafted`). Astrid's Creativity (about 800 ex) allows a second one: finished daggers with two
  crafted modifiers are not a fair comparison. Exclude bases that have one (trade filter "# Crafted Modifiers" in a "not" group).

## 1. Attack ring with Swift Alloy

Adds 7 to 9% attack speed (suffix), which rings cannot roll naturally. Cost 11 ex.

- **Buy (best):** [three flat attack damage modifiers, two of them high, one resistance of 30%+, three suffixes, nothing crafted or fractured](https://www.pathofexile.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/H4sIAAAAAAAAA5VU246CMBD9lz4b0wtt1V_ZEFJLa5ogJb0Yjem_b9HEhYWu7hMwM-dGGe7ABxGiB4c7sEMwtgcH4JWMThw7BdLm0c_trzsIt0HlruhbsAHadEG5Z8O0uTx4FVu7fV6aPp6PyjVWNz5qba7N2bY-wy6ii2oUO5usRFKq0-bFLG3sw8rQipq6Dp2RJmxHew2BBNM9ZLsdGOlWJhDlBBHIWVWaqCDjkOEKFycQp1VVUUoZ-MA2_pft32jE0_skC8kiaBJuAcJFpZ-8CxD75OTQB6-AcExHX3x57rCYBmMIMd-vpCmDEOOIcEYKStM0vQ1rX_icj-0QIRhmupdgaQWkEzqodn0HUHqL107IEN0fDHWqJ4afQZrJ8-RWiqBO1t1mGy-kVN7n6taZ_jSuvRPOhPlQLuU_QrabZb0s0Vvn4pDTzqBadP6BTekbQ97bTXIEAAA):
  25 / 41 / 82 / 102 / 102 (2,301 listed). "High" = average of 17 physical, 27 fire, 22 cold or 26 lightning.
- **67%:** the resistance stays. [Those](https://www.pathofexile.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/H4sIAAAAAAAAA5WT22rDMAyG30XXofjstK8yQvEctxiyJPgwVoLffU4LW7LUNLuzJX369dtoAh9UiB5OEwxjsEMPJ_BGR6feOwOpuudz-m2CcBtNzqq-hQoutgvGPRK2zWHzNXZW23CYgbOoMaUEMQmpSdUPq4fYh0x_qi6aWfPDZkGaXvajiBJ-RKKuYW73pAJzSTFFUrBSBUNCIkEYKVZgyRljnHOxZ2zyr7H_0lim1042kkVoYW4DkaLSr98NJNKOJ8A7noBKwue55PbfUdENIQgReXzipgxhITGVghaUmtQshn0YOy_ui6NWwVwHd1tthdLaeJ-jB2f767waTjkb1kU5lLcmT5h1vS61H5yLYzDtCr2ozt_ZlL4BOrQIp5YDAAA) ask 1,071 / 1,785 / 1,785 / 1,785 / 1,785 / 2,142 (690 listed).
- **33%:** the resistance goes. Rings without it ask 357 three times, then 714 (1,806 listed).
- **Average if sold at the cheapest price:** about 830 for 40 to 115 in. The cheapest bases have one weak damage modifier, and so do the
  cheapest finished rings, so compare with rings that look like yours.
- **No resistance to protect:** three junk suffixes, base 10 to 54 (28 December), result 357. No risk.
- Fire and cold for bows (85% and 70% of them use it), physical for two-hand swords (94%).

## 2. Boots with Mystic Alloy

Adds +10 to 15 Spirit (suffix, `AlloySpiritOnBoots1`), which boots cannot roll naturally. Cost 16 ex.

- **Buy (best):** [35% movement speed, 80+ life, two resistances of 30%+, third suffix junk, nothing crafted or fractured](https://www.pathofexile.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/H4sIAAAAAAAAA5VS0Y6DIBD8F55Ng6D17K9cjEGEC4mKWaBpY_j3W-slp1GvuSdgd2dmZ9mJOC98cOQ2ETt6YwdyI07JAKLpFInJK4_pz4n456gwK4aWJESbzitYEqbFsHqMnZHGX2ZAzVhOc86LvMDau-iCmhV6g_Q8jzE5BHFWljwraMZ3oA_6CxqdCq29LEc9hL5RUFtdu6C1edS9bd1eNMZqJvjxIG0Y_K6Ixbe-0BLLWcayA1_0zFfGGKWsKFn2D1B6LVJeXPmJ0trNYP3Rj5zNSYLQXrXHg0rfz1mDkD7AHwxVrFb9LH3Wq_fqKoVXXxaemwUU0NsAl8ZaXD38FBBg_LYEQ7ie2CyKOnlGbgHCiF43UC0698LG-A3VtasR_wIAAA):
  20 / 41 / 41 / 61 / 82 / 102 (4,472 listed). Junk = stun threshold, attribute, regeneration, reduced freeze.
- **33%:** the junk goes. [Two resistances and Spirit](https://www.pathofexile.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/H4sIAAAAAAAAA5VRy47DIBD7F85VRQYITX9lFVWUkBUSDRGPaquIf99J00OybQ57g7E99sgTiUmlHMl5In5M1g_kTKLROairM6QcnjjCXxNJj9EgqoaOHEhvXTJhAWyHYx1Un0x3nPkX1pwq4FTKGle8COZndFbbtDAABBWMSSFx2V25bOYIN4v-TJQdEYOmYVxSzt5EJ1pKO8teKbXPQ3pjQfmQ_I8HkyCAA_8QjO4F4wCUgmyA_0NU1bJismY7Tm1pV2GXwy6r_-qpVTLfPjw2Lapw8zkcr95jf3h3UMGmLQVH2DHmQ9eo95b7EPKI1W6kvXLxqS3lF74TjThEAgAA): 714 / 1,071 / 1,071 / 1,428 / 1,785 (45 listed, 8 to 47 hours old).
- **67%:** one resistance goes. One resistance and Spirit still asks 122 / 245 / 306 / 306 / 326 (360 listed).
- **Average if sold at the cheapest price:** about 320 for 36 to 118 in.
- **No-risk version:** [one resistance that is fractured, two junk suffixes](https://www.pathofexile.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/H4sIAAAAAAAAA5VS246DIBD9F55No4Bl7a9sGoJcNiQqZoBNG8O_L9Ymq6s-7BMwM-ecOcNMyAcRoke3CbkxWDegG_JaRhBtp1EqXvmc_pxQeI46Z8WgUIGM7YKGJWFVDuvH2Flpw2UGcIzrsiaE1SzXfosu6lmht5me1CkVhyCCm4ZQVlKyA32Uv6DR66jcZTn4EPtWA3eG-2iMffDeKb8XTek-E7w9SBeHsCuq0oEvA0KGCFq9eyQM15hiemBs1eMfFMW4LDFrMP0PqrqyirArOdFaGxpcOPqUs1FJECZodTyraqa-r9gWFb56r65SBP3l4LnZIAG9i3Bpncu7k6cKAmzYluRQ3q_sPYt6eUbuAOKYO91Ajej8C5vSD9F2cJzAAgAA): 20 to 50, always gives the 122 to 306 pair of boots.
- **Better odds:** one of the two resistances fractured makes it 50%, but those bases ask 204 and up.
- With 30% movement speed instead of 35% the one-resistance result asks about the same, 102 to 306.
- **Do not use Sinistral Crystallisation here:** it would remove movement speed or life.

## 3. Physical dagger with Perfect Essence of Battle

Adds +2 to Level of all Attack Skills (suffix, `EssenceAttackSkillLevel1H1`). Cost 39 ex.

- **Buy:** [350+ physical DPS, three suffixes, no +level, nothing crafted or fractured](https://www.pathofexile.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/H4sIAAAAAAAAA4VR0W6EIBD8F56N0XoXe_crjSEcLIZEgS5LexfDvxdr09NEW16AnZ3Z2czEAgmKgV0n5jwZZ9mVBZARxW0AlopvPMNvE6OHh4wKq1jBtBkIcAGMymUfICpXLhe3cbwBcqd5iFqbOx-dCpn2IYYI87DR5ElNSl0qfpWtoz1luPvBSEPlbIU3VXOuT1XTtmym7nRc6tf2dHl5wkfWJApNoPa91elfvkYhKeIfCl3qVgsti_LVf_WUgqB3-Ngk8QnCO1sq0feAcxoo0NC2J5dyUNltnhrkkbpDjD4vu6FqMYQfLrxH40ewdCDglQ_P3M5Vms8X88etST4CAAA): 204 / 306 / 326 / 408 (484 listed). Take one whose
  suffixes are all junk. Example seen: Honed Dagger, 360 DPS, junk = attribute requirements, mana leech, mana on kill, for 204.
- **Result:** [350+ DPS with +2](https://www.pathofexile.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/H4sIAAAAAAAAA3VQ0WrDMAz8Fz-HkC4rhf7KKEa1lWCwY0-Wt5bgf5_SlJIw6hfZOt3pzrPKDFyyOs8qJnZxUmeV0RSCq0dVmwcu8Nes-J5QUJisatTgPCOtgLPSxlvyzjhuF4Luu_54-Oz600lmf8AXXDYEJ_IftTZPTspYbGzXoqcSrkg6DtoQDIxWh2jzP_6hUQFuUmu91MvGyepQb96bqwHGMdJ9F_QXIcWptTCOSEtYAnK8n5GW_IN4lu3ZvFOPRCWJ5R11AJ-fXPwuLgWc-I1Asim_EvbHri7nDzR8yGCdAQAA): 510 / 694 / 714 (2,472 listed).
- **With attack speed among the suffixes:** 67% to keep it. Losing it drops the DPS by its share, so skip it unless the base is cheap.
- **400+ DPS no longer pays:** the cheap bases of 28 December (714) are gone, the next ask 2,142; finished ones ask 1,071 to 2,499.

## 4. Physical dagger with Perfect Essence of Abrasion

Adds "Gain 15 to 20% of Damage as Extra Physical Damage" (**prefix**). Cost 4 ex plus Omen of Dextral Crystallisation (136).

- **Buy:** [350+ physical DPS, an open prefix, nothing crafted](https://www.pathofexile.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/H4sIAAAAAAAAA5VQ0W7DIAz8F56jqF02TemvTBWiwYmQAnjGdI0i_n3OUlXJQx7GC9jH3fk8q8SGc1KXWUVkF4O6qARdJnMbQZXqDxf4a1Y8IQhqglWV6t3IQCvgrLQxQbaxXi8dsr8B6dhr8MiTRoLePbSPNgn5bsYMi6V34ncu5Vqql36I_B_9jkzPYA-lqycfHji6znG9BNLvp3P71ny2TavE_LrxW-fQm3rz7AzDEGnaresHDMZQWzMMQMvKyJDj_R9pyTZlGpkrdUfqkSijhNlRezOmJxe-s0MPgQ8E0GJ6ZW8-TmU5v87DN7DjAQAA): 714 / 714 / 1,071 (95 listed), with only junk suffixes.
- **How:** Dextral Crystallisation removes a junk suffix, the essence fills the open prefix. The result is fixed.
- **Result:** [the same with one crafted modifier](https://www.pathofexile.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/H4sIAAAAAAAAA3VP24qDMBD9l3kWadcti_2VUsLUjBIwl50k7RbJv3dcpehD8zLJnEvOmSAmTDnCeQIfkvEOzhCpy4y3kaBU_7jAlwnSM5Cg6DRU0JsxES-A0bLuGPtEup756vtwbL-an7ZpxWIlhEhZ-3oZymV7I1a-V6tQWa-jGN9xzDTHsUayHCuw-CezlGu5br5d4qjNe3PtMNHg-blr9SAM3tUah4F4bsbIJu05spLSRUBrYvfJ3TPnIJF30h7HuGrpN5tgyaUPBkGH-G7YnA5lPi_TpYG4igEAAA): 2,499 / 2,499 / 2,856 / 3,570 (64 listed, 0 to 73 hours old). Few copies and no sales data: make one at most.

## 5. Melee gloves with Essence of Horror

**29 December:** bases went up to 5,355 / 5,712 / 7,140 (68 listed), Horror to 461. Finished ones ask 10,710 / 10,710 / 13,566. After 12 hours the
cheapest (6,426) and one more were gone, and several sellers had cut prices. It can still pay, but slowly, and with 15 divines or more tied up.
The prices below are from 28 December.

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
Crystallisation (72), use a Swift Alloy (11). If a prefix disappears and the attack speed lands in the open suffix, it works for Horror too.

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


## Checked and rejected

| Idea | Why not |
| --- | --- |
| Two-hand sword + Perfect Essence of Battle (+3) | 600+ DPS bases with three usable suffixes ask 714 / 1,428, finished ones 1,071 to 1,428. At 640+ the base asks 5,355, a finished 650+ asks 2,142 |
| Two-hand sword + Perfect Essence of Abrasion | Base with an open prefix 714 and up, finished ones from 306 |
| Physical bow + Perfect Essence of Battle (+2) | 450+ DPS: base 1,071, finished 1,071 |
| Bone on a finished +3 sword with an open prefix | 600 DPS in about 7%, 650 in 1 to 2% of tries |
| Two-hand sword or bow from a magic base | T3 increased physical reaches 600 (sword) in 10% and 450 (bow) in 1% of simulated tries |
| +3 melee amulet, with Spirit or with +20% maximum quality (Essence of the Breach) | +3 melee is 0.1 to 0.3% per slam; for the quality, the base asks 714 and the finished one 357 to 714 |
| Gloves + Prismatic Alloy (elemental penetration) | Base 1 ex, result 204 to 714, but only 32 listed and most for days: hardly anyone buys it |
| Melee gloves + Mystic Alloy (area for attacks) | Same expensive base as Horror, finished ones ask 2,856 and up |
| Body armour + Perfect Essence of the Body | Finished ones with 400+ Energy Shield ask 2 to 20 |
| Quiver + Essence of Hysteria | Finished ones ask 5 to 20, the essence costs 239. Mystic Alloy on quivers and Sorcery on staves: no finished ones listed with the filters used |
| Dagger + Prismatic Alloy (ailment magnitude) | 22 listed from 7,140, too few to judge |
| Boots with Essence of Horror | Finished ones ask 54 to 357, below the essence |
| Belts with Bloodvial of Sevira, Ruby with Potent Liquid Ferocity, Rithva rings | Vial or emotion costs more than the average result (28 December) |

Sword odds use two-hand mace weights, since Craft of Exile has none for swords.

## Sales check

Listings of 28 December (20 cheapest of each) looked up again after about 12 hours. "Gone" can also mean taken down.

| Item | Gone | Asking prices of the gone ones |
| --- | --- | --- |
| Daggers, 400+ DPS, +2 attack skills | 11 of 20 | 1,071, 1,428, 2,142 three times, 2,499, 2,856 five times |
| Rings with attack speed | 6 of 20 | 102, 306, 1,071 twice, 1,428 twice |
| Gloves with Horror, +2 melee, attack speed | 2 of 20 | 6,426 and 12,852 |

Boots with Spirit, rings with a resistance and daggers from today are remembered in Eric's Chrome (trade site storage, `bigCraftWatch2`:
name, time and listing ids), not checked yet. Fetch the ids as `tradeGone` does and count `gone`.

## Guides and pages used

- https://mobalytics.gg/poe-2/guides/essences (a full side "will be forced to remove" a modifier of that side)
- https://conquestcapped.com/guides/path-of-exile-2/weapon-crafting/ (the same rule, and Crystallisation omens for Battle)
- https://mobalytics.gg/poe-2/guides/cast-speed-blood-mage-gloves-craft (Sinistral Crystallisation removes a prefix and Horror is added)
- https://poe2db.tw/us/Mystic_Alloy and /Swift_Alloy (what each alloy adds, prefix or suffix)
- https://poe2crafting.com/guides/poe2-reforging-bench-forgemarks (Bloodvial pools); poe.ninja builds, level 85+, 2026-12-28
