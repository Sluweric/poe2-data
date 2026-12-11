#!/usr/bin/env bash
# Full refresh after a patch: fetch -> build -> weights -> prices -> changelog.
# Usage: scripts/update.sh "<League Name for prices>"   (run from the repo root)
set -euo pipefail
cd "$(dirname "$0")/.."
LEAGUE="${1:-auto}"  # auto: current challenge league, never Standard (scripts/prices.py)
python3 -I scripts/fetch.py | tail -3
LABEL=$(python3 -I -c "import json,glob,os;f=max(glob.glob('sources/manifest-*.json'),key=os.path.getmtime);print(json.load(open(f))['label'])")
echo "$LABEL" > VERSION
python3 -I scripts/pob_generated.py "$LABEL" || echo "WARN: PoB not set up; 8 generated uniques missing (bash pob/setup.sh)"
python3 -I scripts/prices.py "$LEAGUE"
python3 -I scripts/build.py "$LABEL"
# Path of Building's reading of every stat line and gem stat (classifies data/stats.jsonl), then rebuild with it
if python3 -I scripts/pob_modparse.py "$LABEL"; then python3 -I scripts/build.py "$LABEL"; else echo "WARN: PoB not set up; stats classified from stat id words only"; fi
python3 -I scripts/synergy.py build   # synergy links and research queue (docs/synergy.md)
python3 -I scripts/coe_weights.py
mkdir -p changelog
python3 -I scripts/diff.py HEAD > "changelog/$LABEL.md"
echo "Built $LABEL. Review changelog/$LABEL.md, then run: python3 -I scripts/stale_docs.py"
