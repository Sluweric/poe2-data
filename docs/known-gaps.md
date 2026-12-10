---
verified_patch: 0.5.5 data + 1.0.0 notes
confidence: list of known unknowns; update whenever one is found or fixed
sources: build review on 2026-12-10
---
# Known gaps and open questions

| Area | Gap | Workaround |
| --- | --- | --- |
| All data | Mined data is 0.5.5.10. No 1.0 export existed on 2026-12-10 | Patch notes override; rebuild when GGG and RePoE publish 1.0 |
| Duelist, Shadow | Ascendancies, ~55 new skills, new bases, new uniques not in data | Patch notes sections "New Class" |
| Mod weights | Real weights are server-side. Craft of Exile estimates (data dated 2026-06-16) cover most single and hybrid mods on gear; a few tiers per base still lack a weight | `odds.py` lists unknown-weight tiers separately |
| Passive points | 0.5 total 123 (99 levels + 24 quests); 1.0 quest total unknown after Interludes removal | Verify in game |
| Gem rules | Resolved from the game glossary: only Lineage supports (and global persistent-skill supports) are limited to one skill | |
| Conversion scaling | Resolved: converted/gained damage scales only with final-type mods (glossary + PoB) | |
| Defence formulas | 0.5 formulas from PoB; 1.0 notes do not mention formula changes | Recheck when PoB ships 1.0 |
| League material | Conquerors of Wraeclast reforging material: name and rules not published | Update after launch |
| Unique mods | 42 uniques are name-only stubs (1.0-new, renamed, tablets, relics, 6 missing from PoB/RePoE); 126 have outdated mods per the 1.0 notes (`patch_changes`) | Read the patch-note line; rebuild after PoB updates |
| Unique acquisition | Pre-1.0 wiki data; 38 restricted uniques have no documented source | Ask the user / check wiki after launch |
| Currency list | Game files include PoE1 leftovers; `traded_on_ninja` flags what is actually traded | Prefer items with the flag |
| Tree class variants | GGG export lacks class-specific node replacements; taken from PoB's tree (72 nodes) | Recheck when PoB ships the 1.0 tree |
| Path of Building | PoB is on tree 0_5 until it ships 1.0; default config assumes a pinnacle boss | See `docs/pob.md`; trust the game over PoB |
| Masteries | Tree export has mastery nodes without stats | Treated as non-allocatable |
