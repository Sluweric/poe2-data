---
verified_patch: 0.5.5 tree export (GGG) + 1.0.0 patch notes
confidence: structure from official export; point totals marked where unverified
sources: data/tree/*, scripts/tree.py, sources/patch-notes/1.0.0.md "Passive Skill Tree Changes"
---
# Passive skill tree

## Structure in one picture

- One shared tree for all 12 classes. There are **6 start positions, each shared by two classes**
  (`data/tree/classes.json`). Classes on the same start differ in ascendancies and base attributes, not tree access.

| Start node | Classes | Base Str/Dex/Int |
| --- | --- | --- |
| 47175 | Marauder*, Warrior | 15 / 7 / 7 |
| 54447 | Witch, Sorceress | 7 / 7 / 15 |
| 50459 | Ranger, Huntress | 7 / 15 / 7 |
| 50986 | Duelist, Mercenary | 11 / 11 / 7 |
| 44683 | Shadow, Monk | 7 / 11 / 11 |
| 61525 | Templar*, Druid | 11 / 7 / 11 |

\* Marauder and Templar are not playable yet. Duelist (Knight, Master at Arms) and Shadow (Assassin,
Infiltrator) arrive in 1.0; their ascendancies are not in the 0.5 export. Classes, ascendancies and their 1.0
changes: `docs/classes/README.md`.

- Node kinds (`kind` field): `small` (2,813 in 0.5), `notable` (968), `keystone` (33), `attribute` (293),
  `jewel_socket`, `mastery` (art/group markers, not allocatable on the main path), `class_start`,
  `ascendancy_start`. Anoint-only notables (`anoint_only: true`, 22) exist only through anointing with Liquid
  Emotions (`anoint_recipe`).
- **Attribute nodes**: "+5 to any Attribute"; you pick Str, Dex or Int when allocating. They form the "highways".
- **Multiple-choice nodes** (`multiple_choice`): allocating the parent lets you pick one `choice_option` node.
  1.0 shows several ascendancy choices as lists and makes existing characters reselect.
- **Ascendancy**: separate small trees (`ascendancy` field, ~17-24 nodes each). Points come from ascension
  trials (8 in 0.5: 4 ascensions x 2; verify for 1.0). Some ascendancy nodes grant extra passive points or let you
  start from another class's start (e.g. "Path of the Warrior").
- **Class-specific node variants** (`class_variants`, 72 nodes): some nodes are replaced for one class or
  ascendancy. Witch (23), Druid (18), Huntress (18) and Abyssal Lich (13) see a different notable or small node in
  the same spot, e.g. 3823 is "Elemental Force" for everyone but "Power of the Dead" (minion damage) for Witch.
  The GGG export lacks these; they come from Path of Building's tree. `tree.py near/path/skill` apply them when you
  name the class.
- **Weapon set points**: some points can be assigned per weapon set; the Witchhunter's Weapon Master turns 100
  points into weapon set points.

## How to use it step by step

1. `python3 -I scripts/tree.py near <Class> 10` lists notables, keystones and sockets within 10 points.
2. `python3 -I scripts/tree.py find "<stat text>"` finds every node with that stat (e.g. "Minion", "Ignite").
3. `python3 -I scripts/tree.py path <Class> "<node name or id>"` gives the cheapest path and its point cost.
4. `python3 -I scripts/tree.py sum <id> <id> ...` adds up the stats of a planned node set.
5. `indexes/tree-tag-to-nodes.json` maps derived tags (fire, minion, armour, ...) to node ids for quick scans.

## Which nodes affect a skill?

There is no game-data link between a skill and the nodes that scale it: a node says "increased Spell Damage" and a
skill has the `Spell` type; the game applies the stat when the skill's types and damage match. Two ways to get it:

1. **Exact (preferred): Path of Building.** `python3 -I scripts/pob.py nodes Sorceress Frostbolt` tries every node
   on a level 90 character and ranks them by % damage for that skill, plus life/ES. With a PoB code instead of a
   class and skill, it ranks the best next nodes for that build with point cost and gain per point. See
   `docs/pob.md` for setup and limits (default enemy is a pinnacle boss; attack skills need `--weapon`).
2. **Approximate, no setup:** `python3 -I scripts/tree.py skill Frostbolt [Sorceress 12]` matches the skill's
   `skill_types` to node `tags`. Checked against PoB for Frostbolt: it finds 83% of the nodes PoB finds, but only
   41% of what it lists really matters (it cannot read conditions like "Fire Spells" or "Slam Skills"). Use it to
   browse, not to decide.

Path rules used by the script: start node is free; ascendancy, mastery, anoint-only, choice-option and other
classes' start nodes are not walkable. Jewel sockets on the 0.5 highways are walkable nodes.

## 1.0 changes that invalidate 0.5 tree data

Until the 1.0 export is fetched (GGG said shortly before release), treat paths and node lists as approximate:

- Free respec for everyone. 300+ new nodes: Duelist/Mercenary 140, Shadow/Monk 166, Huntress/Ranger 31 + 35
  flask nodes, Warrior fissure 22, totems 37, Witch/Sorceress physical spell/pin 23, mana flask 23, decay 12,
  fragment skills 20, Druid recoup 5, Mercenary ignite 8.
- **Jewel sockets moved off the attribute highways**: 63 sockets behind notables. Use `/reclaimjewels` in game.
- New keystones: Emergency Aid, Trarthan Ingenuity (Duelist/Mercenary), Arcane Archery (Ranger/Huntress),
  Withering Disintegration and Indomitable Will (Witch/Sorceress), Embrace the Night (Shadow/Monk).
  Reworked: Pain Attunement, Unwavering Stance, Dance with Death (moved to Duelist area).
- Removed almost all increased Critical Hit Chance, all max charge nodes except the old +2 notables (now +1),
  and most sources of bleed, poison, incision, armour break, blind, daze and impale.
- Flask nodes: during-effect bonuses became fixed-duration; recovery and charge gain values roughly x2-2.5.
- Radius jewels have 30% smaller radius.

## Gaps

- `tags` on nodes are keyword matches on stat text, not game logic. For "does it apply", use Path of Building.

- Total passive points from levels and quests in 1.0 (Interludes removed) is not in the data; verify in game.
- Mastery nodes in the export carry no stats in 0.5; they are treated as non-allocatable markers.
