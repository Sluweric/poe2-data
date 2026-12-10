# My builds

Eric's own characters as Path of Building codes, one file per build: `<name>.pob`. `scripts/my_builds.py`
recalculates them and keeps the last result in `<name>.stats.json`, so changes after a patch, hotfix or
Path of Building update show up as numbers. How to get a code in here: `docs/my-characters.md`.

```
python3 -I scripts/my_builds.py add <name> "<PoB code>"
python3 -I scripts/my_builds.py check            # all builds, with changes since the last check
python3 -I scripts/my_builds.py next <name>      # best next passive nodes, per point
```
